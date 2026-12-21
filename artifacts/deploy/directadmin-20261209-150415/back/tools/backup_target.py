"""Consistent, private, read-only MySQL snapshot. Does not restore or delete data."""

from datetime import datetime
import hashlib, json, re
from pathlib import Path
from sqlalchemy import create_engine, text
from sqlalchemy.pool import NullPool
from app.config import DATABASE_URL, BACKUP_DIR


def backup(label="manual"):
    if not re.fullmatch(r"[a-z0-9-]+", label):
        raise ValueError("Invalid backup label")
    folder = BACKUP_DIR / (datetime.now().strftime("%Y%m%d-%H%M%S-%f") + "-" + label)
    folder.mkdir(parents=True, exist_ok=False)
    engine = create_engine(
        DATABASE_URL,
        poolclass=NullPool,
        hide_parameters=True,
        connect_args={"connect_timeout": 10, "read_timeout": 30},
    )
    manifest = {
        "tables": {},
        "transaction": "REPEATABLE READ, READ ONLY, WITH CONSISTENT SNAPSHOT",
    }
    with engine.connect() as db:
        db.execute(text("SET SESSION TRANSACTION ISOLATION LEVEL REPEATABLE READ"))
        db.execute(text("START TRANSACTION WITH CONSISTENT SNAPSHOT, READ ONLY"))
        tables = [r[0] for r in db.execute(text("SHOW TABLES"))]
        for name in tables:
            if not re.fullmatch(r"[A-Za-z0-9_]+", name):
                raise RuntimeError("Unexpected table name")
            ddl = db.execute(text(f"SHOW CREATE TABLE `{name}`")).first()[1]
            (folder / (name + ".sql")).write_text(ddl + ";\n", encoding="utf-8")
            count = 0
            datafile = folder / (name + ".jsonl")
            with datafile.open("x", encoding="utf-8") as target:
                for record in db.execute(text(f"SELECT * FROM `{name}`")).mappings():
                    target.write(
                        json.dumps(dict(record), ensure_ascii=False, default=str) + "\n"
                    )
                    count += 1
            manifest["tables"][name] = {
                "rows": count,
                "sha256": hashlib.sha256(datafile.read_bytes()).hexdigest(),
                "schema_sha256": hashlib.sha256(
                    (folder / (name + ".sql")).read_bytes()
                ).hexdigest(),
            }
        db.rollback()
    engine.dispose()
    (folder / "manifest.json").write_text(
        json.dumps(manifest, indent=2), encoding="utf-8"
    )
    return folder


if __name__ == "__main__":
    print(str(backup()))
