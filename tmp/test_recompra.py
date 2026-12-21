import os
import pathlib
import sys
import tempfile
import uuid
from decimal import Decimal

sys.path.insert(0, r"D:\Projetos\opportunityead\backend")
envfile = pathlib.Path(tempfile.mkdtemp()) / "test.env"
envfile.write_text(
    "APP_SECRET=" + "a" * 48 + "\n"
    "DATABASE_URL=mysql+pymysql://u:p@127.0.0.1/testdb\n"
    "PUBLIC_URL=http://localhost:5173\n"
    "MERCADO_PAGO_ENABLED=false\n",
    encoding="utf-8",
)
os.environ["OPPORTUNITY_ENV_FILE"] = str(envfile)

from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from app import database

test_engine = create_engine(
    "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
)
database.engine = test_engine
database.SessionLocal = sessionmaker(
    bind=test_engine, autoflush=False, expire_on_commit=False
)

import app.models as models

database.Base.metadata.create_all(test_engine)

from app.main import app
from app.services import commerce as service
from app.services.security import digest
from fastapi.testclient import TestClient

with database.SessionLocal() as db:
    db.add(models.Course(slug="curso-pago", title="Curso Pago", status="publish", price=Decimal("50.00")))
    db.add(models.Course(slug="curso-gratis", title="Curso Gratis", status="publish", price=Decimal("0.00")))
    db.commit()

client = TestClient(app, base_url="http://localhost:5173")
H = {"Origin": "http://localhost:5173"}
billing = dict(
    first_name="Ana", last_name="Silva", email="ana@example.com",
    phone="11999999999", cpf="12345678901", address_1="Rua A", number="10",
    city="Sao Paulo", state="SP", postcode="01001000",
)

# 1. Carrinho com curso pago
r = client.put("/api/cart/items", json={"course_id": 1, "quantity": 1}, headers=H)
assert r.status_code == 200, r.text
assert len(client.get("/api/cart").json()["items"]) == 1

# 2. Pagamento aprovado -> pedido processing + carrinho esvaziado
with database.SessionLocal() as db:
    cart = db.scalar(select(models.Cart))
    items, total = service.priced_items(db, cart.items)
    order = models.Order(
        request_id=str(uuid.uuid4()), cart_id=cart.id, access_hash="",
        billing=billing, items=items, total=total, discounts=[],
        status="pending", payment_attempt=str(uuid.uuid4()), payment_data={},
    )
    db.add(order)
    db.flush()
    order.access_hash = digest(service.order_token(order))
    db.commit()
    payment = {
        "id": 123, "live_mode": False, "external_reference": str(order.id),
        "currency_id": "BRL", "transaction_amount": float(total),
        "status": "approved", "payment_method_id": "pix",
        "metadata": {"opportunity_request_id": order.request_id},
    }
    service.apply_payment(db, order, payment)
    db.commit()
    assert order.status == "processing", order.status
    assert db.scalar(select(models.Outbox).where(models.Outbox.event_key == f"enroll:{order.id}"))
r = client.get("/api/cart")
assert r.json()["items"] == [], r.text
print("OK 1: pagamento aprovado esvazia o carrinho e gera matricula")

# 3. Nova compra apos pagamento: adicionar outro curso e criar pedido gratis
r = client.put("/api/cart/items", json={"course_id": 2, "quantity": 1}, headers=H)
assert r.status_code == 200, r.text
r = client.post(
    "/api/orders",
    json={"request_id": str(uuid.uuid4()), "billing": billing, "consent": True},
    headers=H,
)
assert r.status_code == 201, r.text
assert r.json()["status"] == "processing", r.text
assert client.get("/api/cart").json()["items"] == []
print("OK 2: nova compra (pedido gratis) criada e carrinho esvaziado")

# 4. Terceira compra: carrinho volta a aceitar itens
r = client.put("/api/cart/items", json={"course_id": 1, "quantity": 1}, headers=H)
assert r.status_code == 200, r.text
assert len(client.get("/api/cart").json()["items"]) == 1
print("OK 3: carrinho aceita novos itens apos compras concluidas")

# 5. Idempotencia: mesmo request_id devolve o mesmo pedido; novo request_id cria outro
rid = str(uuid.uuid4())
body = {"request_id": rid, "billing": billing, "consent": True}
client.put("/api/cart/items", json={"course_id": 1, "quantity": 0}, headers=H)
client.put("/api/cart/items", json={"course_id": 2, "quantity": 1}, headers=H)
r1 = client.post("/api/orders", json=body, headers=H)
assert r1.status_code == 201, r1.text
client.put("/api/cart/items", json={"course_id": 2, "quantity": 1}, headers=H)
r2 = client.post("/api/orders", json=body, headers=H)
assert r2.status_code in (200, 201) and r2.json()["id"] == r1.json()["id"], r2.text
body["request_id"] = str(uuid.uuid4())
r3 = client.post("/api/orders", json=body, headers=H)
assert r3.status_code == 201 and r3.json()["id"] != r1.json()["id"], r3.text
print("OK 4: request_id novo cria pedido novo; repetido retorna o existente")

print("TODOS OS TESTES PASSARAM")