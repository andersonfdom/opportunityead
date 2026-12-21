"""Restore only into an EMPTY database supplied as RESTORE_DATABASE_URL.
Dry-run is default. Original/source databases must never be supplied here.
"""

import argparse, hashlib, json, os, re
from pathlib import Path
from sqlalchemy import create_engine, text
from sqlalchemy.engine import make_url
from sqlalchemy.pool import NullPool
from app.config import DATABASE_URL


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("folder", type=Path)
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args()
    manifest = json.loads((args.folder / "manifest.json").read_text(encoding="utf-8"))
    schemas_verified = 0
    for table, record in manifest["tables"].items():
        if not re.fullmatch("opportunity_[a-z_]+", table):
            raise RuntimeError("Unexpected backup table")
        if (
            hashlib.sha256((args.folder / (table + ".jsonl")).read_bytes()).hexdigest()
            != record["sha256"]
        ):
            raise RuntimeError("Backup integrity failure")
        schema_hash = record.get("schema_sha256")
        if schema_hash:
            if (
                hashlib.sha256(
                    (args.folder / (table + ".sql")).read_bytes()
                ).hexdigest()
                != schema_hash
            ):
                raise RuntimeError("Backup schema integrity failure")
            schemas_verified += 1
        elif args.apply:
            raise RuntimeError(
                "This historical backup has no schema checksum; review it before restoration"
            )
    if not args.apply:
        print(
            json.dumps(
                {
                    "verified_tables": len(manifest["tables"]),
                    "verified_schemas": schemas_verified,
                    "writes": 0,
                }
            )
        )
        return
    url = os.environ.get("RESTORE_DATABASE_URL", "")
    if not url:
        raise RuntimeError("Set a separate empty RESTORE_DATABASE_URL")
    target = make_url(url)
    current = make_url(DATABASE_URL)
    if (target.host, target.database) == (
        current.host,
        current.database,
    ) or target.database == "anderson_opportunityead":
        raise RuntimeError("Refusing source/current database")
    engine = create_engine(url, poolclass=NullPool, hide_parameters=True)
    with engine.connect() as db:
        if db.execute(text("SHOW TABLES")).first():
            raise RuntimeError("Restore destination must be empty")
        # DDL may include references created later; constraint enforcement resumes before data insertion.
        db.execute(text("SET FOREIGN_KEY_CHECKS=0"))
        try:
            for table in manifest["tables"]:
                db.exec_driver_sql(
                    (args.folder / (table + ".sql")).read_text(encoding="utf-8")
                )
        finally:
            db.execute(text("SET FOREIGN_KEY_CHECKS=1"))
        db.commit()
        from sqlalchemy import inspect

        order = inspect(db).get_sorted_table_and_fkc_names()
        for table, _ in order:
            if table not in manifest["tables"]:
                continue
            for line in (
                (args.folder / (table + ".jsonl"))
                .read_text(encoding="utf-8")
                .splitlines()
            ):
                row = json.loads(line)
                if any(not re.fullmatch("[A-Za-z0-9_]+", key) for key in row):
                    raise RuntimeError("Invalid column")
                cols = ",".join("`" + key + "`" for key in row)
                params = ",".join(":" + key for key in row)
                db.execute(
                    text(f"INSERT INTO `{table}` ({cols}) VALUES ({params})"), row
                )
        db.commit()
    print(
        json.dumps(
            {"restored_tables": len(manifest["tables"]), "existing_data_deleted": 0}
        )
    )


if __name__ == "__main__":
    main()
