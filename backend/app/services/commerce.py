from decimal import Decimal
import hashlib
import hmac
import logging
import os
import secrets
import time
import uuid
import httpx
from fastapi import HTTPException
from sqlalchemy import select
from app.config import APP_SECRET, COOKIE_SECURE, INTEGRATIONS_ENABLED, PUBLIC_URL
from app.models import Cart, Course, Order, Outbox, PaymentEvent
from app.services.security import digest

logger = logging.getLogger("opportunity.checkout")

# O Mercado Pago recusa cartão abaixo deste valor (HTTP 400, cause 4037); PIX aceita R$ 0,01.
MIN_CARD_AMOUNT = Decimal("0.50")


def provider_reason(payload):
    """Resumo da rejeição do provedor, sem corpo bruto nem dados de cartão."""
    if not isinstance(payload, dict):
        return ""
    causes = payload.get("cause")
    descriptions = (
        [
            str(cause["description"])
            for cause in causes
            if isinstance(cause, dict) and cause.get("description")
        ]
        if isinstance(causes, list)
        else []
    )
    parts = [str(payload[key]) for key in ("error", "message") if payload.get(key)]
    return " ".join(parts + descriptions[:3])[:300]


class MercadoPagoError(HTTPException):
    def __init__(self, provider_status, reason=""):
        self.provider_status = provider_status
        self.reason = reason
        super().__init__(
            502,
            "Não foi possível processar o pagamento. Confira os dados ou tente novamente.",
        )


def get_cart(db, request, response=None):
    token = request.cookies.get("oe_cart", "")
    cart = (
        db.scalar(select(Cart).where(Cart.token_hash == digest(token)))
        if token
        else None
    )
    if cart is None and response is not None:
        token = secrets.token_urlsafe(32)
        cart = Cart(token_hash=digest(token), items=[])
        db.add(cart)
        db.commit()
        response.set_cookie(
            "oe_cart",
            token,
            httponly=True,
            secure=COOKIE_SECURE,
            samesite="lax",
            max_age=2592000,
            path="/",
        )
    return cart


def priced_items(db, items):
    result = []
    total = Decimal("0")
    for item in items:
        course = db.get(Course, item["course_id"])
        if not course or course.status != "publish" or course.price is None:
            raise HTTPException(
                409, "Um produto do carrinho não está disponível para compra."
            )
        if course.price < 1:
            raise HTTPException(
                409,
                "Este produto está com preço em atualização e ainda não pode ser comprado pelo site. Fale com a equipe pelo WhatsApp (11) 93876-9218.",
            )
        quantity = item["quantity"]
        if (
            quantity < 1
            or quantity > 100
            or (course.sold_individually and quantity != 1)
        ):
            raise HTTPException(422, "Quantidade não permitida.")
        subtotal = course.price * quantity
        total += subtotal
        result.append(
            {
                "course_id": course.id,
                "slug": course.slug,
                "title": course.title,
                "sku": course.sku or "",
                "hours": course.hours,
                "image": course.image,
                "quantity": quantity,
                "unit_price": str(course.price),
                "subtotal": str(subtotal),
            }
        )
    return result, total


def cart_data(db, cart):
    items, total = priced_items(db, cart.items) if cart else ([], Decimal("0"))
    from app.services.coupons import discounts

    subtotal = total
    applied = []
    errors = []
    try:
        applied, total = (
            discounts(db, items, cart.coupon_codes or []) if cart else ([], total)
        )
    except HTTPException as error:
        errors = [str(error.detail)]
        applied = [
            {"code": code, "amount": "0", "invalid": True}
            for code in cart.coupon_codes or []
        ]
    return {
        "items": items,
        "total": str(total),
        "subtotal": str(subtotal),
        "currency": "BRL",
        "coupons": applied,
        "coupon_errors": errors,
    }


def consume_cart(db, order):
    cart = db.scalar(select(Cart).where(Cart.id == order.cart_id).with_for_update())
    if not cart:
        return
    purchased = {item["course_id"] for item in order.items}
    cart.items = [r for r in cart.items if r["course_id"] not in purchased]
    cart.coupon_codes = []


def order_token(order):
    return hmac.new(
        APP_SECRET.encode(),
        f"order:{order.id}:{order.request_id}".encode(),
        hashlib.sha256,
    ).hexdigest()


def authorized_order(db, order_id, request, lock=False):
    query = select(Order).where(Order.id == order_id)
    if lock:
        query = query.with_for_update()
    order = db.scalar(query)
    provided = request.headers.get("x-order-token", "")
    cart = get_cart(db, request)
    if not order or not (
        (cart and cart.id == order.cart_id)
        or (provided and hmac.compare_digest(digest(provided), order.access_hash))
    ):
        raise HTTPException(404, "Pedido não encontrado.")
    return order


def order_data(order):
    return {
        "id": order.id,
        "status": order.status,
        "total": str(order.total),
        "currency": order.currency,
        "items": order.items,
        "payment": order.payment_data,
        "payment_id": order.payment_id,
        "discounts": order.discounts or [],
        "access_token": order_token(order),
    }


def payment_configured():
    sandbox = os.getenv("MERCADO_PAGO_SANDBOX", "true").lower() == "true"
    test_keys = [
        os.getenv(key, "").startswith("TEST-")
        for key in ("MERCADO_PAGO_ACCESS_TOKEN", "MERCADO_PAGO_PUBLIC_KEY")
    ]
    enabled = os.getenv("MERCADO_PAGO_ENABLED", str(INTEGRATIONS_ENABLED)).lower() == "true"
    return (
        enabled
        and (all(test_keys) if sandbox else not any(test_keys))
        and all(
            os.getenv(key)
            for key in (
                "MERCADO_PAGO_ACCESS_TOKEN",
                "MERCADO_PAGO_PUBLIC_KEY",
                "MERCADO_PAGO_WEBHOOK_SECRET",
            )
        )
    )


def mp_request(method, path, body=None, idempotency=None):
    token = os.getenv("MERCADO_PAGO_ACCESS_TOKEN", "")
    if not payment_configured():
        raise HTTPException(
            503, "Pagamento temporariamente indisponível. Fale com nossa equipe."
        )
    headers = {"Authorization": "Bearer " + token, "Content-Type": "application/json"}
    if idempotency:
        headers["X-Idempotency-Key"] = idempotency
    try:
        with httpx.Client(
            timeout=20, follow_redirects=False, trust_env=False
        ) as client:
            result = client.request(
                method, "https://api.mercadopago.com" + path, headers=headers, json=body
            )
            if result.status_code >= 400:
                try:
                    reason = provider_reason(result.json())
                except ValueError:
                    reason = ""
                logger.warning(
                    "mercadopago_rejected method=%s path=%s status=%s reason=%s",
                    method,
                    path,
                    result.status_code,
                    reason or "sem detalhes",
                )
                raise MercadoPagoError(result.status_code, reason)
            return result.json()
    except (httpx.HTTPError, ValueError):
        raise HTTPException(
            502,
            "Não foi possível confirmar o pagamento. Consulte o pedido antes de tentar novamente.",
        )


def apply_payment(db, order, payment):
    expected_live = os.getenv("MERCADO_PAGO_SANDBOX", "true").lower() != "true"
    if (
        payment.get("live_mode") is not expected_live
        or str(payment.get("external_reference")) != str(order.id)
        or payment.get("currency_id") != "BRL"
        or Decimal(str(payment.get("transaction_amount", -1))) != order.total
        or (
            not order.payment_id
            and payment.get("metadata", {}).get("opportunity_request_id")
            != order.request_id
        )
    ):
        raise HTTPException(409, "Dados de pagamento incompatíveis com o pedido.")
    payment_id = str(payment["id"])
    if order.payment_id and order.payment_id != payment_id:
        raise HTTPException(409, "Pagamento divergente.")
    order.payment_id = payment_id
    was_enrolled = order.status in {"processing", "completed"}
    status = payment.get("status", "pending")
    if "transaction_amount_refunded" in payment:
        order.payment_data = {
            **order.payment_data,
            "refunded_amount": str(payment["transaction_amount_refunded"]),
        }
    key = f"{payment_id}:{status}"
    if db.get(PaymentEvent, key):
        return
    db.add(PaymentEvent(event_key=key, order_id=order.id, status=status))
    mapped = {
        "approved": "processing",
        "pending": "pending",
        "in_process": "on-hold",
        "authorized": "on-hold",
        "rejected": "failed",
        "cancelled": "cancelled",
        "refunded": "refunded",
        "charged_back": "refunded",
    }.get(status)
    # Late pending/failed events cannot undo a confirmed purchase.
    terminal = order.status in {"refunded", "cancelled"}
    if (
        mapped
        and not terminal
        and not (
            order.status in {"processing", "completed"}
            and mapped in {"pending", "on-hold", "failed"}
        )
    ):
        order.status = mapped
    pix = payment.get("point_of_interaction", {}).get("transaction_data", {})
    if not terminal:
        details = {
            **{
                k: order.payment_data[k]
                for k in ["qr_code", "qr_code_base64", "ticket_url"]
                if k in order.payment_data
            },
            **{
                k: pix[k]
                for k in ["qr_code", "qr_code_base64", "ticket_url"]
                if k in pix
            },
        }
        if payment.get("date_of_expiration"):
            details["expires_at"] = payment["date_of_expiration"]
        if payment.get("status_detail"):
            details["status_detail"] = payment["status_detail"]
        provider_method = payment.get("payment_method_id")
        order.payment_data = {
            **(
                {"refunded_amount": order.payment_data["refunded_amount"]}
                if "refunded_amount" in order.payment_data
                else {}
            ),
            **details,
            "status": status,
            "method": (
                ("pix" if provider_method == "pix" else "card")
                if provider_method
                else order.payment_data.get("method")
            ),
            **({"payment_method_id": provider_method} if provider_method else {}),
        }
    if mapped == "processing" and order.status == "processing":
        consume_cart(db, order)
        event = f"enroll:{order.id}"
        if not db.scalar(select(Outbox.id).where(Outbox.event_key == event)):
            db.add(
                Outbox(
                    event_key=event, kind="enrollment", payload={"order_id": order.id}
                )
            )
    elif mapped in {"cancelled", "refunded"} and order.status == mapped:
        enrolled = was_enrolled or db.scalar(
            select(Outbox.id).where(Outbox.event_key == f"enroll:{order.id}")
        )
        event = f"cancel:{order.id}"
        if enrolled and not db.scalar(select(Outbox.id).where(Outbox.event_key == event)):
            db.add(
                Outbox(
                    event_key=event,
                    kind="enrollment_cancel",
                    payload={"order_id": order.id},
                )
            )


def refresh_payment(db, order):
    """Consulta o provedor e recupera respostas perdidas, sem criar cobranças."""
    payment_id = order.payment_id
    if not payment_id:
        found = mp_request("GET", f"/v1/payments/search?external_reference={order.id}&limit=50")
        records = found.get("results", [])
        matches = [
            record for record in records
            if record.get("metadata", {}).get("opportunity_request_id") == order.request_id
        ]
        if found.get("paging", {}).get("total", len(records)) > len(records) or len(matches) > 1:
            raise HTTPException(409, "Há múltiplas tentativas. Fale com nossa equipe antes de pagar novamente.")
        if not matches:
            return
        payment_id = str(matches[0]["id"])
    record = mp_request("GET", "/v1/payments/" + payment_id)
    apply_payment(db, order, record)


def verify_webhook(request):
    secret = os.getenv("MERCADO_PAGO_WEBHOOK_SECRET", "")
    if not secret:
        raise HTTPException(503, "Integração indisponível.")
    parts = {}
    for value in request.headers.get("x-signature", "").split(","):
        if "=" in value:
            key, data = value.strip().split("=", 1)
            parts[key] = data
    identifier = request.query_params.get("data.id", "").lower()
    request_id = request.headers.get("x-request-id", "")
    ts = parts.get("ts", "")
    try:
        timestamp = int(ts)
        seconds = timestamp / 1000 if timestamp > 10**11 else timestamp
        valid = abs(time.time() - seconds) < 300
    except ValueError:
        valid = False
    manifest = f"id:{identifier};request-id:{request_id};ts:{ts};"
    expected = hmac.new(secret.encode(), manifest.encode(), hashlib.sha256).hexdigest()
    if (
        not valid
        or not identifier.isdigit()
        or not request_id
        or not hmac.compare_digest(parts.get("v1", ""), expected)
    ):
        raise HTTPException(401, "Notificação inválida.")
    return identifier
