"""Additive schema changes only, backed up and inspected before every change."""

from sqlalchemy import inspect, text
from app.database import engine, Base
from app import models
from backup_target import backup


def main():
    inspector = inspect(engine)
    changes = []
    columns = {c["name"]: c for c in inspector.get_columns("opportunity_categories")}
    if not columns["legacy_id"]["nullable"]:
        changes.append(
            "ALTER TABLE opportunity_categories MODIFY COLUMN legacy_id INTEGER NULL"
        )
    for table, column in [
        ("opportunity_carts", "coupon_codes"),
        ("opportunity_orders", "discounts"),
    ]:
        if column not in {c["name"] for c in inspector.get_columns(table)}:
            changes.append(f"ALTER TABLE {table} ADD COLUMN {column} JSON NULL")
    missing = set(Base.metadata.tables) - set(inspector.get_table_names())
    if changes or missing:
        backup("additive-schema")
        with engine.begin() as db:
            for statement in changes:
                db.execute(text(statement))
        Base.metadata.create_all(engine)
        print(
            f"Applied {len(changes)} additive column changes and {len(missing)} new tables. Existing data preserved."
        )
    else:
        print("Schema already current.")


if __name__ == "__main__":
    main()
