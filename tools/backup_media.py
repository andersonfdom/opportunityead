"""Create a private media backup with per-file hashes; never remove source files."""

import hashlib
import json
from datetime import datetime
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED

ROOT = Path(__file__).resolve().parents[1]
folder = ROOT / "artifacts/private/media-backups"
folder.mkdir(parents=True, exist_ok=True)
target = folder / (datetime.now().strftime("%Y%m%d-%H%M%S-%f") + ".zip")
manifest = {}
with ZipFile(target, "x", compression=ZIP_DEFLATED) as archive:
    for path in sorted((ROOT / "frontend/public").rglob("*")):
        if not path.is_file():
            continue
        relative = path.relative_to(ROOT / "frontend/public").as_posix()
        data = path.read_bytes()
        manifest[relative] = {
            "bytes": len(data),
            "sha256": hashlib.sha256(data).hexdigest(),
        }
        archive.writestr(relative, data)
    archive.writestr(
        "BACKUP_MANIFEST.json", json.dumps(manifest, ensure_ascii=False, indent=2)
    )
with ZipFile(target) as archive:
    assert archive.testzip() is None
    assert all(
        hashlib.sha256(archive.read(name)).hexdigest() == entry["sha256"]
        for name, entry in manifest.items()
    )
report = {
    "files": len(manifest),
    "archive_bytes": target.stat().st_size,
    "sha256": hashlib.sha256(target.read_bytes()).hexdigest(),
    "verified": True,
}
(ROOT / "docs/audit/media-backup.json").write_text(
    json.dumps(report, indent=2), encoding="utf-8"
)
print(json.dumps(report))
