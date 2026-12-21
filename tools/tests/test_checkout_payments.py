"""Checkout HTTP com banco isolado e respostas simuladas do provedor."""

from decimal import Decimal
import hashlib
import hmac
from pathlib import Path
import sys
import time
from uuid import uuid4

import pytest
from fastapi import HTTPException
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, func, select
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "backend"))
from app.database import Base, get_db
from app.main import app
from app.models import Course, Order, Outbox, PaymentEvent
from app.services import commerce


@pytest.fixture
def checkout(monkeypatch):
    monkeypatch.setenv("MERCADO_PAGO_ENABLED", "true")
    monkeypatch.setenv("MERCADO_PAGO_SANDBOX", "true")
    monkeypatch.setenv("MERCADO_PAGO_ACCESS_TOKEN", "TEST-fixture-access")
    monkeypatch.setenv("MERCADO_PAGO_PUBLIC_KEY", "TEST-fixture-public")
    monkeypatch.setenv("MERCADO_PAGO_WEBHOOK_SECRET", "fixture-webhook-secret")
    monkeypatch.setattr(commerce, "INTEGRATIONS_ENABLED", False)
    engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    Base.metadata.create_all(engine)
    with Session(engine) as db:
        db.add(Course(id=1, slug="produto-teste", title="Produto de teste", status="publish",
                      price=Decimal("700.00"), regular_price=Decimal("700.00")))
        db.add(Course(id=2, slug="produto-centavo", title="Produto de um centavo", status="publish",
                      price=Decimal("0.01"), regular_price=Decimal("0.01")))
        db.commit()

    def database():
        with Session(engine, expire_on_commit=False) as db:
            yield db

    app.dependency_overrides[get_db] = database
    state = {
        "payments": {},
        "calls": [],
        "status": "pending",
        "timeout": False,
        "reject": False,
    }

    def provider(method, path, body=None, idempotency=None):
        state["calls"].append((method, path, body, idempotency))
        if path.startswith("/v1/payments/search"):
            records = list(state["payments"].values())
            return {"results": records, "paging": {"total": len(records)}}
        if method == "POST" and path == "/v1/payments":
            if state["reject"]:
                raise commerce.MercadoPagoError(400)
            record = {**body, "id": 9001, "live_mode": False, "currency_id": "BRL",
                      "status": state["status"], "date_of_expiration": "2030-12-31T23:59:59.000-03:00",
                      "point_of_interaction": {"transaction_data": {
                          "qr_code": "PIX-TESTE", "qr_code_base64": "dGVzdA=="}}}
            state["payments"]["9001"] = record
            if state["timeout"]:
                raise HTTPException(502, "Resposta do provedor interrompida.")
            return record
        if method == "GET" and path.startswith("/v1/payments/"):
            return state["payments"][path.rsplit("/", 1)[1]]
        raise AssertionError((method, path))

    monkeypatch.setattr(commerce, "mp_request", provider)
    with TestClient(app, base_url="https://shop.test") as client:
        state.update(client=client, engine=engine)
        yield state
    app.dependency_overrides.pop(get_db)
    engine.dispose()


def create_order(fixture, request_id=None, course_id=1):
    client = fixture["client"]
    response = client.put("/api/cart/items", json={"course_id": course_id, "quantity": 1})
    assert response.status_code == 200
    payload = {"request_id": request_id or str(uuid4()), "consent": True, "billing": {
        "first_name": "Teste", "last_name": "Checkout", "email": "checkout@example.com",
        "phone": "21999999999", "cpf": "12345678909", "address_1": "Rua de teste",
        "number": "1", "city": "Rio de Janeiro", "state": "RJ", "postcode": "20000000"}}
    result = client.post("/api/orders", json=payload)
    assert result.status_code == 201, result.text
    return result.json(), payload


def pay(fixture, order, method="pix"):
    payload = {"method": method}
    if method == "card":
        payload.update(token="fixture-card-token", payment_method_id="master", installments=1,
                       cardholder_email="checkout@example.com", identification_type="CPF",
                       identification_number="12345678909")
    return fixture["client"].post(f'/api/orders/{order["id"]}/payment', json=payload,
                                   headers={"X-Order-Token": order["access_token"]})


@pytest.mark.parametrize("method", ["pix", "card"])
def test_checkout_uses_server_price_and_does_not_duplicate_orders_or_charges(checkout, method):
    order, payload = create_order(checkout)
    duplicate = checkout["client"].post("/api/orders", json=payload)
    assert duplicate.json()["id"] == order["id"]
    result = pay(checkout, order, method)
    assert result.status_code == 200, result.text
    assert result.json()["total"] == "700.00"
    assert result.json()["payment"]["method"] == method
    assert pay(checkout, order, method).status_code == 200
    posts = [call for call in checkout["calls"] if call[0] == "POST"]
    assert len(posts) == 1
    assert posts[0][2]["transaction_amount"] == 700
    assert posts[0][3]
    with Session(checkout["engine"]) as db:
        assert db.scalar(select(func.count()).select_from(Order)) == 1


@pytest.mark.parametrize(
    "public_url,expected",
    [
        ("http://localhost:5173", None),
        ("http://127.0.0.1:5173", None),
        ("https://checkout.example.com", "https://checkout.example.com/api/webhooks/mercadopago"),
    ],
)
def test_notification_url_is_only_sent_to_public_origins(
    checkout, monkeypatch, public_url, expected
):
    monkeypatch.setattr("app.routers.commerce.PUBLIC_URL", public_url)
    order, _ = create_order(checkout)
    assert pay(checkout, order).status_code == 200
    post = next(call for call in checkout["calls"] if call[0] == "POST")
    assert post[2].get("notification_url") == expected


def test_provider_timeout_recovers_existing_payment_without_new_charge(checkout):
    order, _ = create_order(checkout)
    checkout.update(timeout=True, status="approved")
    assert pay(checkout, order, "card").status_code == 502
    checkout["timeout"] = False
    result = pay(checkout, order, "card")
    assert result.status_code == 200 and result.json()["status"] == "processing"
    assert len([call for call in checkout["calls"] if call[0] == "POST"]) == 1


def test_signed_webhook_and_repeated_notifications_only_enqueue_once(checkout):
    order, _ = create_order(checkout)
    assert pay(checkout, order).status_code == 200
    checkout["payments"]["9001"]["status"] = "approved"
    timestamp = str(int(time.time() * 1000))
    manifest = f"id:9001;request-id:fixture;ts:{timestamp};"
    signature = hmac.new(b"fixture-webhook-secret", manifest.encode(), hashlib.sha256).hexdigest()
    headers = {"X-Request-ID": "fixture", "X-Signature": f"ts={timestamp},v1={signature}"}
    client = checkout["client"]
    assert client.post("/api/webhooks/mercadopago?data.id=9001", json={}).status_code == 401
    for _ in range(2):
        assert client.post("/api/webhooks/mercadopago?data.id=9001", headers=headers, json={}).status_code == 200
    with Session(checkout["engine"]) as db:
        assert db.get(Order, order["id"]).status == "processing"
        assert db.scalar(select(func.count()).select_from(Outbox)) == 1
        assert db.scalar(select(func.count()).select_from(PaymentEvent)) == 2


def test_refresh_updates_pix_even_without_webhook_and_never_creates_charge(checkout):
    order, _ = create_order(checkout)
    pay(checkout, order)
    checkout["payments"]["9001"]["status"] = "approved"
    result = checkout["client"].post(f'/api/orders/{order["id"]}/refresh',
                                      headers={"X-Order-Token": order["access_token"]})
    assert result.status_code == 200 and result.json()["status"] == "processing"
    assert len([call for call in checkout["calls"] if call[0] == "POST"]) == 1
    checkout["client"].cookies.clear()
    assert checkout["client"].post(f'/api/orders/{order["id"]}/refresh').status_code == 404


@pytest.mark.parametrize("field,value", [("transaction_amount", 1), ("currency_id", "USD"), ("live_mode", True)])
def test_reconciliation_rejects_wrong_amount_currency_and_environment(checkout, field, value):
    order, _ = create_order(checkout)
    pay(checkout, order)
    checkout["payments"]["9001"].update({field: value, "status": "approved"})
    assert checkout["client"].post(f'/api/orders/{order["id"]}/refresh',
                                    headers={"X-Order-Token": order["access_token"]}).status_code == 409
    with Session(checkout["engine"]) as db:
        assert db.get(Order, order["id"]).status == "pending"
        assert db.scalar(select(func.count()).select_from(Outbox)) == 0


def test_payment_feature_can_be_enabled_without_other_integrations(checkout, monkeypatch):
    assert commerce.payment_configured()
    monkeypatch.setenv("MERCADO_PAGO_SANDBOX", "false")
    assert not commerce.payment_configured()  # chaves TEST nunca habilitam produção
    monkeypatch.setenv("MERCADO_PAGO_ACCESS_TOKEN", "APP_USR-fixture")
    monkeypatch.setenv("MERCADO_PAGO_PUBLIC_KEY", "APP_USR-fixture")
    assert commerce.payment_configured()
    monkeypatch.setenv("MERCADO_PAGO_ENABLED", "false")
    assert not commerce.payment_configured()


def test_validation_rejection_rotates_idempotency_key(checkout):
    order, _ = create_order(checkout)
    checkout["reject"] = True
    assert pay(checkout, order, "card").status_code == 502
    checkout["reject"] = False
    assert pay(checkout, order, "card").status_code == 200
    posts = [call for call in checkout["calls"] if call[0] == "POST"]
    assert len(posts) == 2
    assert posts[0][3] != posts[1][3]


def test_card_below_provider_minimum_is_rejected_before_charging(checkout):
    order, _ = create_order(checkout, course_id=2)
    assert order["total"] == "0.01"
    result = pay(checkout, order, "card")
    assert result.status_code == 422 and "R$ 0,50" in result.json()["detail"]
    assert not [call for call in checkout["calls"] if call[0] == "POST"]
    assert pay(checkout, order, "pix").status_code == 200


def test_pending_cancellation_does_not_revoke_enrollment(checkout):
    order, _ = create_order(checkout)
    assert pay(checkout, order).status_code == 200
    checkout["payments"]["9001"]["status"] = "cancelled"
    timestamp = str(int(time.time() * 1000))
    manifest = f"id:9001;request-id:cancel-fixture;ts:{timestamp};"
    signature = hmac.new(
        b"fixture-webhook-secret", manifest.encode(), hashlib.sha256
    ).hexdigest()
    result = checkout["client"].post(
        "/api/webhooks/mercadopago?data.id=9001",
        headers={
            "X-Request-ID": "cancel-fixture",
            "X-Signature": f"ts={timestamp},v1={signature}",
        },
        json={},
    )
    assert result.status_code == 200
    with Session(checkout["engine"]) as db:
        assert db.get(Order, order["id"]).status == "cancelled"
        assert db.scalar(select(func.count()).select_from(Outbox)) == 0


def test_order_is_recovered_by_token_after_cart_cookie_is_lost(checkout):
    order, _ = create_order(checkout)
    result = pay(checkout, order)
    assert result.json()["payment_id"] == "9001"
    assert result.json()["payment"]["expires_at"] == "2030-12-31T23:59:59.000-03:00"
    checkout["client"].cookies.clear()
    recovered = checkout["client"].get(
        f'/api/orders/{order["id"]}', headers={"X-Order-Token": order["access_token"]}
    )
    assert recovered.status_code == 200
    assert recovered.json()["payment"]["qr_code"] == "PIX-TESTE"
    assert checkout["client"].get(f'/api/orders/{order["id"]}').status_code == 404


def test_refund_revokes_enrollment_once(checkout):
    checkout["status"] = "approved"
    order, _ = create_order(checkout)
    assert pay(checkout, order).json()["status"] == "processing"
    checkout["payments"]["9001"].update(
        status="refunded", transaction_amount_refunded="700.00"
    )
    timestamp = str(int(time.time() * 1000))
    manifest = f"id:9001;request-id:refund-fixture;ts:{timestamp};"
    signature = hmac.new(
        b"fixture-webhook-secret", manifest.encode(), hashlib.sha256
    ).hexdigest()
    headers = {
        "X-Request-ID": "refund-fixture",
        "X-Signature": f"ts={timestamp},v1={signature}",
    }
    for _ in range(2):
        result = checkout["client"].post(
            "/api/webhooks/mercadopago?data.id=9001", headers=headers, json={}
        )
        assert result.status_code == 200
    with Session(checkout["engine"]) as db:
        assert db.get(Order, order["id"]).status == "refunded"
        kinds = list(db.scalars(select(Outbox.kind).order_by(Outbox.id)))
        assert kinds == ["enrollment", "enrollment_cancel"]
