import os
from sqlalchemy import create_engine, text

for line in open(".env", encoding="utf-8"):
    if "=" in line and not line.startswith("#"):
        k, v = line.split("=", 1)
        os.environ.setdefault(k.strip(), v.strip().strip("'\""))

e = create_engine(os.environ["DATABASE_URL"], connect_args={"connect_timeout": 20})
with e.begin() as c:
    c.execute(
        text("update opportunity_courses set price=:p, updated_at=now() where id=146"),
        {"p": "0.50"},
    )
    r = c.execute(
        text(
            "update opportunity_orders set status='cancelled', updated_at=now() "
            "where status='pending' and payment_id is null"
        )
    )
    print("orders_cancelled:", r.rowcount)
with e.connect() as c:
    print("curso 146:", list(c.execute(text(
        "select id,slug,price,regular_price,status from opportunity_courses where id=146"
    ))))
    print("pedidos:", list(c.execute(text(
        "select id,total,status,payment_id from opportunity_orders order by id"
    ))))
