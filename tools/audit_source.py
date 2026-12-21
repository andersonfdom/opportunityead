"""Read-only inventory. Never bootstraps PHP or executes SQL from archives."""

from pathlib import Path
from collections import Counter
import hashlib
import json
import re

ROOT = Path(__file__).resolve().parents[1]
WP = Path(r"D:\xampp\htdocs\opportunityead.com")
OUT = ROOT / "docs" / "audit"
PRIVATE = ROOT / "artifacts" / "private"


def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2), encoding="utf-8")


def archive_entries(path):
    with path.open("rb") as stream:
        while header := stream.read(4377):
            if len(header) != 4377:
                raise ValueError("Truncated archive header")
            if not header.strip(b"\x00"):
                break
            name = header[:255].split(b"\x00")[0].decode("utf-8", "replace")
            size = int(header[255:269].split(b"\x00")[0])
            prefix = header[281:].split(b"\x00")[0].decode("utf-8", "replace")
            member = (prefix + "/" + name).lstrip("./")
            offset = stream.tell()
            if size < 0 or offset + size > path.stat().st_size:
                raise ValueError("Invalid archive member size")
            yield member, size, offset
            stream.seek(offset + size)


def main():
    files = []
    # Skip duplicate installation and backup data when fingerprinting source.
    for base in [
        "wp-content/themes",
        "wp-content/plugins/opportunity-core",
        "wp-content/plugins/escolaavancada",
        "wp-content/mu-plugins",
        "docs",
    ]:
        for p in (WP / base).rglob("*"):
            if p.is_file():
                files.append(
                    {
                        "path": p.relative_to(WP).as_posix(),
                        "bytes": p.stat().st_size,
                        "sha256": hashlib.file_digest(
                            p.open("rb"), "sha256"
                        ).hexdigest(),
                    }
                )
    write(OUT / "source-files.json", files)
    plugins = []
    for folder in (WP / "wp-content/plugins").iterdir():
        if folder.is_dir():
            for p in folder.glob("*.php"):
                s = p.read_text(encoding="utf-8", errors="replace")[:8192]
                m = re.search(r"Plugin Name:\s*([^\r\n]+)", s)
                if m:
                    version = re.search(r"Version:\s*([^\r\n]+)", s)
                    plugins.append(
                        {
                            "directory": folder.name,
                            "file": p.name,
                            "name": m[1].strip(),
                            "version": version[1].strip() if version else None,
                        }
                    )
    write(OUT / "plugins.json", plugins)
    media = []
    for p in (WP / "wp-content/uploads").rglob("*"):
        if p.is_file():
            media.append(
                {
                    "path": p.relative_to(WP / "wp-content/uploads").as_posix(),
                    "bytes": p.stat().st_size,
                    "extension": p.suffix.lower(),
                }
            )
    write(OUT / "uploads.json", media)
    archives = []
    for path in sorted(
        (WP / "wp-content/ai1wm-backups").glob("*.wpress"), reverse=True
    ):
        entries = list(archive_entries(path))
        archives.append(
            {
                "archive": path.name,
                "bytes": path.stat().st_size,
                "entries": len(entries),
                "database": [x for x in entries if x[0].endswith(".sql")],
                "theme_functions": [
                    x for x in entries if x[0].endswith("opportunity-ead/functions.php")
                ],
            }
        )
        write(OUT / (path.stem + "-manifest.json"), entries)
        # Extract only SQL as inert evidence; never restore into any server.
        if path.name.startswith("opportunityead.com-"):
            for member, size, offset in entries:
                if member in ("database.sql", "package.json"):
                    PRIVATE.mkdir(parents=True, exist_ok=True)
                    with path.open("rb") as stream:
                        stream.seek(offset)
                        (PRIVATE / member).write_bytes(stream.read(size))
    write(OUT / "archives.json", archives)
    print(
        json.dumps(
            {
                "files_fingerprinted": len(files),
                "plugins": plugins,
                "uploads": dict(Counter(x["extension"] for x in media)),
                "archives": archives,
            },
            ensure_ascii=False,
        )
    )


if __name__ == "__main__":
    main()
