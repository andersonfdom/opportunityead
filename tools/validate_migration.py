"""Read-only reconciliation; publish counts and failures, never private records."""

import hashlib
import json
import re
from pathlib import Path
from sqlalchemy import create_engine, inspect, text
from sqlalchemy.pool import NullPool
from app.config import DATABASE_URL, ROOT
from app.main import app
from app.services.course_import import normalize


def main():
    source = ROOT / "artifacts/private/source-database"

    def rows(name):
        return [
            json.loads(line)
            for line in (source / (name + ".jsonl"))
            .read_text(encoding="utf-8")
            .splitlines()
        ]

    posts = {p["ID"]: p for p in rows("wp_posts")}
    terms = {t["term_id"]: t for t in rows("wp_terms")}
    tax = {t["term_taxonomy_id"]: t for t in rows("wp_term_taxonomy")}
    course_categories = {}
    for link in rows("wp_term_relationships"):
        term = tax.get(link["term_taxonomy_id"], {})
        if term.get("taxonomy") == "product_cat":
            course_categories.setdefault(link["object_id"], []).append(
                terms[term["term_id"]]["slug"]
            )
    source_keys = {
        m["post_id"]: m["meta_value"]
        for m in rows("wp_postmeta")
        if m["meta_key"] == "_opportunity_course_source_key"
    }
    key_failures = []
    for id, key in source_keys.items():
        if not any(
            hashlib.sha256(
                (slug + "|" + normalize(posts[id]["post_title"])).encode()
            ).hexdigest()
            == key
            for slug in course_categories.get(id, [])
        ):
            key_failures.append(id)
    engine = create_engine(DATABASE_URL, poolclass=NullPool, hide_parameters=True)
    inspector = inspect(engine)
    tables = inspector.get_table_names()

    def quoted(value):
        if not re.fullmatch(r"[a-zA-Z0-9_]+", value):
            raise ValueError("Unexpected identifier")
        return "`" + value + "`"

    report = {
        "tables": {},
        "orphan_relationships": [],
        "import_source_keys": len(source_keys),
        "import_key_mismatches": key_failures,
    }
    with engine.connect() as db:
        db.execute(text("SET SESSION TRANSACTION READ ONLY"))
        for table in tables:
            report["tables"][table] = db.scalar(
                text("SELECT COUNT(*) FROM " + quoted(table))
            )
            for fk in inspector.get_foreign_keys(table):
                local, remote = fk["constrained_columns"], fk["referred_columns"]
                conditions = " AND ".join(
                    "a." + quoted(a) + "=b." + quoted(b) for a, b in zip(local, remote)
                )
                nonnull = " AND ".join("a." + quoted(c) + " IS NOT NULL" for c in local)
                missing = db.scalar(
                    text(
                        "SELECT COUNT(*) FROM "
                        + quoted(table)
                        + " a LEFT JOIN "
                        + quoted(fk["referred_table"])
                        + " b ON "
                        + conditions
                        + " WHERE "
                        + nonnull
                        + " AND b."
                        + quoted(remote[0])
                        + " IS NULL"
                    )
                )
                if missing:
                    report["orphan_relationships"].append(
                        {"table": table, "count": missing}
                    )
        actual_courses = dict(
            db.execute(
                text(
                    "SELECT legacy_id,status FROM opportunity_courses WHERE legacy_id IS NOT NULL"
                )
            ).all()
        )
        expected_courses = {
            id: p["post_status"]
            for id, p in posts.items()
            if p["post_type"] == "product" and p["post_status"] == "publish"
        }
        report["published_source_courses"] = len(expected_courses)
        report["course_publication_mismatches"] = [
            id
            for id, status in expected_courses.items()
            if actual_courses.get(id) != status
        ]
        report["active_users"] = db.scalar(
            text("SELECT COUNT(*) FROM opportunity_users WHERE active=1")
        )
        report["active_admins"] = db.scalar(
            text(
                "SELECT COUNT(*) FROM opportunity_users WHERE active=1 AND role='admin'"
            )
        )
        report["unpriced_courses"] = db.scalar(
            text("SELECT COUNT(*) FROM opportunity_courses WHERE price IS NULL")
        )
        report["priced_courses"] = db.scalar(
            text("SELECT COUNT(*) FROM opportunity_courses WHERE price IS NOT NULL")
        )
        report["draft_pages"] = db.scalar(
            text("SELECT COUNT(*) FROM opportunity_pages WHERE status='draft'")
        )
    engine.dispose()
    report["media_files"] = len(
        [p for p in (ROOT / "frontend/public/media").rglob("*") if p.is_file()]
    )
    report["source_writes"] = 0
    (ROOT / "docs/audit/migration-validation.json").write_text(
        json.dumps(report, indent=2), encoding="utf-8"
    )
    paths = app.openapi()["paths"]
    endpoints = [
        {
            "method": method.upper(),
            "path": path,
            "summary": operation.get("summary", ""),
        }
        for path, methods in paths.items()
        for method, operation in methods.items()
        if method in {"get", "post", "put", "patch", "delete"}
    ]
    (ROOT / "docs/audit/endpoints.json").write_text(
        json.dumps(endpoints, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(
        json.dumps(
            {
                "tables": len(tables),
                "endpoints": len(endpoints),
                "media_files": report["media_files"],
                "orphan_relationships": len(report["orphan_relationships"]),
                "import_key_mismatches": len(key_failures),
                "course_publication_mismatches": len(
                    report["course_publication_mismatches"]
                ),
            }
        )
    )


if __name__ == "__main__":
    main()
