"""Scan deliverable text for configured secrets without printing secret values."""

import hashlib
import json
from urllib.parse import urlsplit
from dotenv import dotenv_values
from app.config import ROOT, ENV_FILE


def main():
    env = dotenv_values(ENV_FILE)
    secrets = {
        key: value
        for key, value in env.items()
        if value
        and len(value) >= 8
        and any(x in key for x in ("SECRET", "PASSWORD", "TOKEN"))
    }
    secrets["DATABASE_PASSWORD"] = urlsplit(env.get("DATABASE_URL", "")).password or ""
    access = ROOT / "artifacts/private/administrator-access.txt"
    if access.exists():
        secrets["INITIAL_ADMIN_PASSWORD"] = next(
            (
                line.split(": ", 1)[1]
                for line in access.read_text(encoding="utf-8").splitlines()
                if line.startswith("Senha: ")
            ),
            "",
        )
    findings = []
    scanned = 0
    extra_paths = [ROOT / name for name in ("README.md", "MIGRATION_PROGRESS.md", ".env.example", ".gitignore")]
    extra_paths += list((ROOT / "artifacts/private/logs").glob("*.log"))
    for path in extra_paths:
        if not path.is_file():
            continue
        scanned += 1
        raw = path.read_bytes()
        for key, value in secrets.items():
            if value and value.encode() in raw:
                findings.append({"path": str(path.relative_to(ROOT)), "secret_kind": key})
    for folder in ("backend", "frontend", "tools", "docs"):
        for path in (ROOT / folder).rglob("*"):
            if not path.is_file() or any(
                part in {"node_modules", "__pycache__", ".pytest_cache", "media"}
                for part in path.parts
            ):
                continue
            if path.suffix not in {
                ".py",
                ".ts",
                ".tsx",
                ".js",
                ".mjs",
                ".json",
                ".md",
                ".css",
                ".html",
                ".xml",
                ".txt",
                ".ps1",
                ".php",
            }:
                continue
            raw = path.read_bytes()
            scanned += 1
            for key, value in secrets.items():
                if value and value.encode() in raw:
                    findings.append(
                        {"path": str(path.relative_to(ROOT)), "secret_kind": key}
                    )
    original = ROOT / "frontend/src/styles/original.css"
    source = (
        ROOT.parent.parent
        / "xampp/htdocs/opportunityead.com/wp-content/themes/opportunity-ead/assets/css/main.css"
    )
    report = {
        "files_scanned": scanned,
        "secret_findings": findings,
        "original_css_matches_source": original.read_bytes() == source.read_bytes(),
        "original_css_sha256": hashlib.sha256(original.read_bytes()).hexdigest(),
    }
    (ROOT / "docs/audit/artifact-validation.json").write_text(
        json.dumps(report, indent=2), encoding="utf-8"
    )
    print(json.dumps(report))
    if findings or not report["original_css_matches_source"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
