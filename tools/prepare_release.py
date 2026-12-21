"""Package source, compiled application and public media without local secrets or data."""

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlsplit
from zipfile import ZipFile, ZIP_DEFLATED
from dotenv import dotenv_values
from app.config import ROOT, ENV_FILE


def main():
    env = dotenv_values(ENV_FILE)
    secrets = [
        v.encode()
        for k, v in env.items()
        if v and len(v) > 7 and any(s in k for s in ("SECRET", "PASSWORD", "TOKEN"))
    ]
    password = urlsplit(env.get("DATABASE_URL", "")).password
    if password:
        secrets.append(password.encode())
    excluded = {"node_modules", "__pycache__", ".pytest_cache", ".venv", ".git"}
    files = []
    for folder in ("backend", "frontend", "tools"):
        for path in (ROOT / folder).rglob("*"):
            if not path.is_file() or excluded.intersection(path.parts):
                continue
            if path.name.startswith(".env") or path.suffix in {".env", ".log", ".pyc"}:
                continue
            relative = path.relative_to(ROOT).as_posix()
            if relative.startswith(
                (
                    "frontend/dist/media/",
                    "frontend/dist/server/media/",
                    "frontend/dist/server/theme/",
                )
            ):
                continue  # The SSR server serves media from public, not these Vite copies.
            files.append(path)
    files.extend((ROOT / "docs").glob("*.md"))
    files.extend(
        ROOT / name
        for name in ("README.md", "MIGRATION_PROGRESS.md", ".env.example", ".gitignore")
    )
    report_names = [
        "tests.xml",
        "site-validation.json",
        "responsive-validation.json",
        "restore-validation.json",
        "mysql-concurrency.json",
        "smtp-validation.json",
        "mercadopago-sandbox-validation.json",
        "artifact-validation.json",
        "media-backup.json",
        "source-preservation.json",
        "native-ui-validation.json",
        "native-data-validation.json",
    ]
    files.extend(
        ROOT / "docs/audit" / name
        for name in report_names
        if (ROOT / "docs/audit" / name).is_file()
    )
    if not (ROOT / "frontend/dist/server/entry-server.js").is_file():
        raise RuntimeError("Build the application first")
    folder = ROOT / "artifacts/releases"
    folder.mkdir(parents=True, exist_ok=True)
    destination = folder / (
        "opportunityead-review-"
        + datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S")
        + ".zip"
    )
    manifest = {}
    with ZipFile(destination, "x", compression=ZIP_DEFLATED) as archive:
        for path in sorted(set(files)):
            data = path.read_bytes()
            if any(secret in data for secret in secrets):
                raise RuntimeError("Configured secret detected; release refused")
            name = path.relative_to(ROOT).as_posix()
            manifest[name] = {
                "bytes": len(data),
                "sha256": hashlib.sha256(data).hexdigest(),
            }
            archive.writestr(name, data)
        archive.writestr("RELEASE_MANIFEST.json", json.dumps(manifest, indent=2))
    with ZipFile(destination) as archive:
        assert archive.testzip() is None
        for name, entry in manifest.items():
            assert hashlib.sha256(archive.read(name)).hexdigest() == entry["sha256"]
    report = {
        "path": str(destination.relative_to(ROOT)),
        "files": len(manifest),
        "bytes": destination.stat().st_size,
        "sha256": hashlib.sha256(destination.read_bytes()).hexdigest(),
        "contains_credentials": False,
        "contains_database_snapshot": False,
        "status": "review-not-production-approved",
    }
    (ROOT / "docs/audit/release-package.json").write_text(
        json.dumps(report, indent=2), encoding="utf-8"
    )
    print(json.dumps(report))


if __name__ == "__main__":
    main()
