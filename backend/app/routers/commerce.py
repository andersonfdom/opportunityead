import os
import uuid
from typing import Literal
from urllib.parse import urlparse
from pydantic import BaseModel, ConfigDict, Field, EmailStr
from fastapi import APIRouter, Depends, Request, Response, HTTPException
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from app.database import get_db
from app.config import INTEGRATIONS_ENABLED, PUBLIC_URL
from app.models import Cart, Course, Order, Outbox
from app.services import commerce as service
from app.services import coupons
from app.services.security import (
    check_origin,
    digest,
    fingerprint,
    rate_limit,
    current_user,
    optional_user,
)

router = APIRouter(prefix="/api", tags=["Loja"])


class CartChange(BaseModel):
    model_config = ConfigDict(extra="forbid")
    course_id: int = Field(gt=0)
    quantity: int = Field(ge=0, le=100)


class Billing(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    first_name: str = Field(min_length=1, max_length=60)
    last_name: str = Field(min_length=1, max_length=60)
    email: EmailStr
    phone: str = Field(min_length=8, max_length=30)
    cpf: str = Field(pattern=r"^\d{11}$")
    address_1: str = Field(min_length=1, max_length=190)
    number: str = Field(min_length=1, max_length=20)
    city: str = Field(min_length=1, max_length=120)
    state: str = Field(pattern=r"^[A-Z]{2}$")
    postcode: str = Field(pattern=r"^\d{8}$")


class Checkout(BaseModel):
    request_id: uuid.UUID
    billing: Billing
    consent: Literal[True]


class Payment(BaseModel):
    model_config = ConfigDict(extra="forbid")
    method: Literal["pix", "card"]
    token: str = Field(default="", max_length=200)
    payment_method_id: str = Field(
        default="", max_length=50, pattern=r"^[A-Za-z0-9_]*$"
    )
    issuer_id: str = Field(default="", max_length=50, pattern=r"^[0-9]*$")
    installments: int = Field(default=1, ge=1, le=12)
    cardholder_email: EmailStr | None = None
    identification_type: Literal["CPF", "CNPJ"] | None = None
    identification_number: str = Field(default="", pattern=r"^(\d{11}|\d{14})?$")


@router.get("/cart")
def cart(request: Request, db=Depends(get_db)):
    return service.cart_data(db, service.get_cart(db, request))


@router.put("/cart/items")
def change(
    payload: CartChange, request: Request, response: Response, db=Depends(get_db)
):
    check_origin(request)
    cart = service.get_cart(db, request, response)
    cart = db.scalar(select(Cart).where(Cart.id == cart.id).with_for_update())
    items = [r for r in cart.items if r["course_id"] != payload.course_id]
    if payload.quantity:
        items.append(payload.model_dump())
    if len(items) > 100:
        raise HTTPException(422, "Carrinho excede o limite de itens.")
    service.priced_items(db, items)
    cart.items = items
    db.commit()
    return service.cart_data(db, cart)


@router.get("/checkout/config")
def config():
    return {
        "enabled": service.payment_configured(),
        "public_key": os.getenv("MERCADO_PAGO_PUBLIC_KEY", ""),
        "sandbox": os.getenv("MERCADO_PAGO_SANDBOX", "true").lower() == "true",
        "methods": ["card", "pix"],
        "guest_checkout": True,
        "currency": "BRL",
    }


@router.post("/orders", status_code=201)
def checkout(payload: Checkout, request: Request, db=Depends(get_db)):
    check_origin(request)
    rate_limit(db, "checkout:" + fingerprint(request), 10, 900)
    cart = service.get_cart(db, request)
    if not cart:
        raise HTTPException(422, "Seu carrinho está vazio.")
    cart = db.scalar(select(Cart).where(Cart.id == cart.id).with_for_update())
    existing = db.scalar(
        select(Order).where(Order.request_id == str(payload.request_id))
    )
    if existing:
        if existing.cart_id != cart.id:
            raise HTTPException(409, "Solicitação já utilizada.")
        return service.order_data(existing)
    items, total = service.priced_items(db, cart.items)
    if not items:
        raise HTTPException(422, "Seu carrinho está vazio.")
    discounts, total = coupons.discounts(
        db, items, cart.coupon_codes or [], str(payload.billing.email), reserve=True
    )
    if total > 0 and not service.payment_configured():
        raise HTTPException(503, "Pagamento temporariamente indisponível. Fale com nossa equipe.")
    user = optional_user(request, db)
    order = Order(
        request_id=str(payload.request_id),
        cart_id=cart.id,
        user_id=user.id if user else None,
        access_hash="",
        billing=payload.billing.model_dump(mode="json"),
        items=items,
        total=total,
        discounts=discounts,
        status="processing" if total == 0 else "pending",
        payment_attempt=str(uuid.uuid4()),
    )
    try:
        db.add(order)
        db.flush()
        order.access_hash = digest(service.order_token(order))
        coupons.reserve(db, order, discounts)
        db.add(Outbox(event_key=f"order:{order.id}",kind="order_notification",payload={"order_id":order.id}))
        if total == 0:
            service.consume_cart(db, order)
            db.add(
                Outbox(
                    event_key=f"enroll:{order.id}",
                    kind="enrollment",
                    payload={"order_id": order.id},
                )
            )
        db.commit()
    except IntegrityError:
        db.rollback()
        order = db.scalar(
            select(Order).where(Order.request_id == str(payload.request_id))
        )
        if not order or order.cart_id != cart.id:
            raise HTTPException(409, "Solicitação já utilizada.")
    return service.order_data(order)


@router.get("/orders/{order_id}")
def order(order_id: int, request: Request, db=Depends(get_db)):
    return service.order_data(service.authorized_order(db, order_id, request))


@router.post("/orders/{order_id}/payment")
def payment(order_id: int, payload: Payment, request: Request, db=Depends(get_db)):
    check_origin(request)
    rate_limit(db, "payment:" + fingerprint(request), 10, 900)
    order = service.authorized_order(db, order_id, request, lock=True)
    if order.total == 0 and order.status in {"processing", "completed"}:
        return service.order_data(order)
    if order.status in {"failed", "cancelled", "refunded"}:
        raise HTTPException(
            409,
            "Este pedido foi encerrado. Inicie um novo pedido para tentar novamente.",
        )
    # Uma resposta perdida não autoriza criar uma nova cobrança.
    service.refresh_payment(db, order)
    if order.payment_id:
        db.commit()
        return service.order_data(order)
    billing = order.billing
    body = {
        "transaction_amount": float(order.total),
        "description": "Opportunity EAD — pedido " + str(order.id),
        "external_reference": str(order.id),
        "metadata": {"opportunity_request_id": order.request_id},
        "payer": {
            "email": billing["email"],
            "first_name": billing["first_name"],
            "last_name": billing["last_name"],
            "identification": {"type": "CPF", "number": billing["cpf"]},
        },
    }
    public = urlparse(PUBLIC_URL)
    if public.scheme in {"http", "https"} and public.hostname not in {
        None,
        "localhost",
        "127.0.0.1",
        "::1",
    }:
        body["notification_url"] = PUBLIC_URL.rstrip("/") + "/api/webhooks/mercadopago"
    if payload.method == "pix":
        body["payment_method_id"] = "pix"
    else:
        if order.total < service.MIN_CARD_AMOUNT:
            raise HTTPException(
                422,
                "O Mercado Pago só aceita pagamento com cartão a partir de "
                "R$ 0,50. Pague com PIX ou ajuste o valor do carrinho.",
            )
        if not payload.token or not payload.payment_method_id:
            raise HTTPException(422, "Confira os dados do cartão.")
        if (
            not payload.cardholder_email
            or not payload.identification_type
            or not payload.identification_number
        ):
            raise HTTPException(422, "Confira os dados do titular do cartão.")
        body["payer"]["email"] = str(payload.cardholder_email)
        body["payer"]["identification"] = {
            "type": payload.identification_type,
            "number": payload.identification_number,
        }
        body.update(
            token=payload.token,
            payment_method_id=payload.payment_method_id,
            installments=payload.installments,
        )
        if payload.issuer_id:
            body["issuer_id"] = payload.issuer_id
    try:
        result = service.mp_request("POST", "/v1/payments", body, order.payment_attempt)
    except service.MercadoPagoError as error:
        if error.provider_status in {400, 422}:
            order.payment_attempt = str(uuid.uuid4())
            db.commit()
        raise
    service.apply_payment(db, order, result)
    db.commit()
    return service.order_data(order)


@router.post("/orders/{order_id}/refresh")
def refresh(order_id: int, request: Request, db=Depends(get_db)):
    check_origin(request)
    rate_limit(db, f"payment-refresh:{order_id}:" + fingerprint(request), 120, 900)
    order = service.authorized_order(db, order_id, request, lock=True)
    if order.status not in {"processing", "completed", "failed", "cancelled", "refunded"}:
        service.refresh_payment(db, order)
        db.commit()
    return service.order_data(order)


@router.post("/webhooks/mercadopago", include_in_schema=False)
def webhook(request: Request, db=Depends(get_db)):
    identifier = service.verify_webhook(request)
    record = service.mp_request("GET", "/v1/payments/" + identifier)
    try:
        order_id = int(record.get("external_reference", ""))
    except (TypeError, ValueError):
        raise HTTPException(400, "Referência inválida.")
    order = db.scalar(select(Order).where(Order.id == order_id).with_for_update())
    if not order:
        raise HTTPException(404, "Pedido não encontrado.")
    service.apply_payment(db, order, record)
    db.commit()
    return {"status": "ok"}


@router.get("/account/orders")
def account_orders(user=Depends(current_user), db=Depends(get_db)):
    return [
        service.order_data(r)
        for r in db.scalars(
            select(Order).where(Order.user_id == user.id).order_by(Order.id.desc())
        )
    ]
