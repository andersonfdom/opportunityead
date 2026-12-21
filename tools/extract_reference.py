"""Extract reviewed theme/plugin files to an isolated analysis directory.

Never modifies or boots the original WordPress. The explicit allowlist excludes
loaders, drop-ins, all third-party plugin bootstrap and WordPress core.
"""

from pathlib import Path
import json
import hashlib
from audit_source import ROOT, WP, PRIVATE, archive_entries

THEME_FILES = [
    "header.php",
    "footer.php",
    "front-page.php",
    "page.php",
    "page-institucional.php",
    "page-institucional-topico.php",
    "page-seja-um-representante.php",
    "page-seja-um-franqueado.php",
    "page-masteres-franqueados.php",
    "page-produtos.php",
    "page-diferenciais.php",
    "inc/template-tags.php",
    "assets/css/main.css",
    "assets/images/logo-opportunity.jpg",
]


def main():
    source = (
        WP / "wp-content/ai1wm-backups/opportunityead.com-20260915-000149-589.wpress"
    )
    allowed = {"themes/opportunity-ead/" + name: name for name in THEME_FILES}
    allowed["plugins/opportunity-core/includes/class-opportunity-core-leads.php"] = (
        "lead-contract.php"
    )
    out = PRIVATE / "reference"
    hashes = []
    with source.open("rb") as stream:
        for name, size, offset in archive_entries(source):
            if name not in allowed:
                continue
            stream.seek(offset)
            data = stream.read(size)
            if name.endswith(".php") and any(
                x in data
                for x in [
                    b"goto ",
                    b"eval(",
                    b"base64_decode(",
                    b"wp_cachepress",
                    b"locale_cache",
                    b"file_put_contents(",
                ]
            ):
                raise ValueError("Unexpected executable indicator in allowlisted file")
            target = out / allowed[name]
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(data)
            hashes.append({"member": name, "sha256": hashlib.sha256(data).hexdigest()})
    (ROOT / "docs/audit/reference-extraction.json").write_text(
        json.dumps(hashes, indent=2), encoding="utf-8"
    )
    print(f"{len(hashes)} reviewed files extracted to private analysis copy.")


if __name__ == "__main__":
    main()
