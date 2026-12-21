"""Snapshot the authorized source using a read-only consistent transaction.

Private JSONL is evidence/backup, never an executable SQL import. Only safe public
metadata and structural summaries are written under docs/.
"""

from pathlib import Path
from collections import Counter, defaultdict
from datetime import date, datetime
import base64
import json
import re
import pymysql
from audit_source import ROOT, WP, OUT, PRIVATE, write


def encode(value):
    if isinstance(value, (date, datetime)):
        return value.isoformat()
    if isinstance(value, bytes):
        return {"__bytes__": base64.b64encode(value).decode()}
    return str(value)


def connect_source():
    source = (WP / "wp-config.php").read_text(encoding="utf-8", errors="replace")

    def val(key):
        match = re.search(
            r"define\(\s*['\"]" + key + r"['\"]\s*,\s*['\"](.*?)['\"]", source
        )
        if not match:
            raise ValueError("Source database setting is not a literal")
        return match[1]

    return pymysql.connect(
        host="64.31.38.98",
        user=val("DB_USER"),
        password=val("DB_PASSWORD"),
        database=val("DB_NAME"),
        charset="utf8mb4",
        connect_timeout=10,
        read_timeout=60,
        cursorclass=pymysql.cursors.DictCursor,
    )


def main():
    folder = PRIVATE / "source-database"
    folder.mkdir(parents=True, exist_ok=True)
    if any(folder.glob("*.jsonl")):
        raise SystemExit(
            "Snapshot already exists; preserve it and choose a new dated directory."
        )
    db = connect_source()
    schema = []
    tables_data = {}
    try:
        with db.cursor() as cursor:
            cursor.execute("SET SESSION TRANSACTION ISOLATION LEVEL REPEATABLE READ")
            cursor.execute("SET SESSION TRANSACTION READ ONLY")
            cursor.execute("START TRANSACTION WITH CONSISTENT SNAPSHOT")
            cursor.execute(
                "SELECT TABLE_NAME,ENGINE,TABLE_COLLATION FROM information_schema.TABLES WHERE TABLE_SCHEMA=DATABASE() ORDER BY TABLE_NAME"
            )
            tables = cursor.fetchall()
            for table in tables:
                name = table["TABLE_NAME"]
                if not re.fullmatch(r"[A-Za-z0-9_]+", name):
                    raise ValueError("Unexpected SQL identifier")
                cursor.execute(
                    "SELECT COLUMN_NAME,COLUMN_TYPE,IS_NULLABLE,COLUMN_KEY,EXTRA FROM information_schema.COLUMNS WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME=%s ORDER BY ORDINAL_POSITION",
                    (name,),
                )
                table["columns"] = cursor.fetchall()
                cursor.execute(
                    "SELECT CONSTRAINT_NAME,COLUMN_NAME,REFERENCED_TABLE_NAME,REFERENCED_COLUMN_NAME FROM information_schema.KEY_COLUMN_USAGE WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME=%s",
                    (name,),
                )
                table["relationships"] = cursor.fetchall()
                cursor.execute(f"SELECT * FROM `{name}`")
                rows = cursor.fetchall()
                table["records"] = len(rows)
                schema.append(table)
                with (folder / f"{name}.jsonl").open("x", encoding="utf-8") as handle:
                    for row in rows:
                        handle.write(
                            json.dumps(row, ensure_ascii=False, default=encode) + "\n"
                        )
                if name in {
                    "wp_posts",
                    "wp_postmeta",
                    "wp_options",
                    "wp_terms",
                    "wp_term_taxonomy",
                    "wp_term_relationships",
                }:
                    tables_data[name] = rows
        db.rollback()
    finally:
        db.close()
    write(OUT / "source-schema.json", schema)
    posts = tables_data["wp_posts"]
    meta = defaultdict(dict)
    for row in tables_data["wp_postmeta"]:
        # Public layout/SEO metadata only. Full metadata remains in private backup.
        if row["meta_key"] in {
            "_wp_page_template",
            "_thumbnail_id",
            "_wp_attached_file",
            "_wp_attachment_image_alt",
            "_opportunity_course_hours",
            "_price",
            "_regular_price",
            "_sale_price",
            "_virtual",
            "_sku",
            "_yoast_wpseo_title",
            "_yoast_wpseo_metadesc",
            "_yoast_wpseo_canonical",
            "rank_math_title",
            "rank_math_description",
            "rank_math_canonical_url",
        }:
            meta[row["post_id"]][row["meta_key"]] = row["meta_value"]
    write(
        OUT / "content-counts.json",
        [
            {"type": k[0], "status": k[1], "count": v}
            for k, v in Counter(
                (p["post_type"], p["post_status"]) for p in posts
            ).items()
        ],
    )
    write(
        OUT / "pages.json",
        [
            {
                k: p[k]
                for k in [
                    "ID",
                    "post_title",
                    "post_name",
                    "post_type",
                    "post_status",
                    "post_parent",
                    "guid",
                    "menu_order",
                ]
            }
            | {"meta": meta[p["ID"]]}
            for p in posts
            if p["post_type"]
            in {"page", "product", "post", "opportunity_course", "op_testimonial"}
        ],
    )
    write(
        OUT / "taxonomy.json",
        {
            "terms": tables_data["wp_terms"],
            "taxonomies": tables_data["wp_term_taxonomy"],
            "relationships": tables_data["wp_term_relationships"],
        },
    )
    allow = {
        "siteurl",
        "home",
        "blogname",
        "blogdescription",
        "template",
        "stylesheet",
        "active_plugins",
        "show_on_front",
        "page_on_front",
        "page_for_posts",
        "permalink_structure",
        "blog_public",
        "woocommerce_shop_page_id",
        "woocommerce_cart_page_id",
        "woocommerce_checkout_page_id",
        "woocommerce_myaccount_page_id",
        "wp_page_for_privacy_policy",
        "woocommerce_permalinks",
    }
    write(
        OUT / "public-options.json",
        {
            r["option_name"]: r["option_value"]
            for r in tables_data["wp_options"]
            if r["option_name"] in allow
        },
    )
    print(
        json.dumps(
            {
                "tables": len(schema),
                "records": sum(t["records"] for t in schema),
                "content": Counter(p["post_type"] for p in posts),
            },
            ensure_ascii=False,
        )
    )


if __name__ == "__main__":
    main()
