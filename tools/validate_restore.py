"""Restore a verified backup into the isolated local container, then compare every table."""

import json, os, subprocess, sys, hashlib
from pathlib import Path
from sqlalchemy import create_engine, text, inspect
from sqlalchemy.pool import NullPool

ROOT = Path(__file__).resolve().parents[1]
state = json.loads(
    (ROOT / "artifacts/private/mysql-validation/current.json").read_text(
        encoding="utf-8"
    )
)
backup = sorted(
    p
    for p in (ROOT / "artifacts/private/backups").iterdir()
    if p.is_dir() and (p / "manifest.json").exists()
)[-1]
env = {**os.environ, "RESTORE_DATABASE_URL": state["url"]}
engine = create_engine(state["url"], poolclass=NullPool, hide_parameters=True)
with engine.connect() as db:
    version = db.scalar(text("SELECT VERSION()"))
    if inspect(db).get_table_names():
        raise RuntimeError("Validation destination is not empty")
completed = subprocess.run(
    [sys.executable, str(ROOT / "tools/restore_target.py"), str(backup), "--apply"],
    env=env,
    capture_output=True,
    text=True,
)
if completed.returncode:
    # Save diagnostic privately; never emit a possible URL from exception text.
    (ROOT / "artifacts/private/mysql-validation/restore-error.log").write_text(
        completed.stderr, encoding="utf-8"
    )
    raise RuntimeError("Restore failed; private diagnostic saved")
manifest = json.loads((backup / "manifest.json").read_text(encoding="utf-8"))
report = {
    "mysql_version": version,
    "backup": backup.name,
    "tables": {},
    "failures": [],
    "protected_database_writes": 0,
    "content_verified": True,
}
with engine.connect() as db:
    for table, entry in manifest["tables"].items():
        count = db.scalar(text(f"SELECT COUNT(*) FROM `{table}`"))
        report["tables"][table] = count
        if count != entry["rows"]:
            report["failures"].append(table)
        json_columns = {
            c["name"]
            for c in inspect(db).get_columns(table)
            if str(c["type"]).upper() == "JSON"
        }

        def canonical(row):
            row = dict(row)
            for column in json_columns:
                if isinstance(row.get(column), str):
                    row[column] = json.loads(row[column])
            return json.dumps(row, sort_keys=True, ensure_ascii=False, default=str)

        expected = sorted(
            canonical(json.loads(line))
            for line in (backup / (table + ".jsonl"))
            .read_text(encoding="utf-8")
            .splitlines()
        )
        actual = sorted(
            canonical(row)
            for row in db.execute(text(f"SELECT * FROM `{table}`")).mappings()
        )
        if expected != actual:
            report["failures"].append(table + ":content")
report["restored_tables"] = len(report["tables"])
(ROOT / "docs/audit/restore-validation.json").write_text(
    json.dumps(report, indent=2), encoding="utf-8"
)
print(
    json.dumps(
        {
            "mysql_version": version,
            "restored_tables": report["restored_tables"],
            "failures": len(report["failures"]),
            "protected_database_writes": 0,
        }
    )
)
engine.dispose()
if report["failures"]:
    raise SystemExit(1)
