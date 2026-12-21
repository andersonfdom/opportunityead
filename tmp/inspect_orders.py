import os, json
from sqlalchemy import create_engine, text

for line in open(".env", encoding="utf-8"):
    if "=" in line and not line.startswith("#"):
        k, v = line.split("=", 1)
        os.environ.setdefault(k.strip(), v.strip().strip("'\""))

e = create_engine(os.environ["DATABASE_URL"], connect_args={"connect_timeout": 20})
with e.connect() as c:
    print("-- pedidos pending sem payment_id --")
    for r in c.execute(text(
        "select id,total,status,payment_id,discounts,cart_id,created_at "
        "from opportunity_orders where status='pending' and payment_id is null order by id"
    )):
        print(list(r))
    print("-- colunas coupon_uses --")
    cols = [x[0] for x in c.execute(text("show columns from opportunity_coupon_uses"))]
    print(cols)
    print("-- coupon_uses --")
    for r in c.execute(text(
        "select " + ",".join(cols) + " from opportunity_coupon_uses limit 10"
    )):
        print(list(r))
    print("-- outbox --")
    for r in c.execute(text("select id,event_key,kind from opportunity_outbox order by id desc limit 10")):
        print(list(r))
    print("-- curso 146 --")
    for r in c.execute(text(
        "select id,slug,title,price,regular_price,status,source_key,sku "
        "from opportunity_courses where id=146"
    )):
        print(list(r))
    print("-- cursos publicados com preco < 0.50 --")
    for r in c.execute(text(
        "select id,slug,price,status from opportunity_courses "
        "where price is not null and price < 0.50 order by price"
    )):
        print(list(r))
