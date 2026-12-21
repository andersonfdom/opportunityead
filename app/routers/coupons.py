from datetime import date
from decimal import Decimal
from typing import Literal
from pydantic import BaseModel, Field, model_validator
from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from app.database import get_db
from app.models import Coupon
from app.services.security import require_admin, check_origin, rate_limit, fingerprint
from app.services import commerce
from app.services.coupons import discounts

router = APIRouter(prefix="/api", tags=["Cupons"])


class Rules(BaseModel):
    expires: date | None = None
    minimum: Decimal = Field(default=0, ge=0, max_digits=12, decimal_places=2)
    maximum: Decimal | None = Field(default=None, ge=0, max_digits=12, decimal_places=2)
    individual_use: bool = False
    exclude_sale: bool = False
    product_ids: list[int] = Field(default_factory=list, max_length=1000)
    exclude_product_ids: list[int] = Field(default_factory=list, max_length=1000)
    category_ids: list[int] = Field(default_factory=list, max_length=100)
    exclude_category_ids: list[int] = Field(default_factory=list, max_length=100)
    emails: list[str] = Field(default_factory=list, max_length=100)
    usage_limit: int | None = Field(default=None, ge=1)
    per_customer: int | None = Field(default=None, ge=1)
    limit_items: int | None = Field(default=None, ge=1)


class CouponEdit(BaseModel):
    code: str = Field(min_length=1, max_length=100, pattern=r"^[A-Za-z0-9_-]+$")
    kind: Literal["percent", "fixed_cart", "fixed_product"]
    amount: Decimal = Field(ge=0, max_digits=12, decimal_places=2)
    active: bool = True
    rules: Rules = Field(default_factory=Rules)

    @model_validator(mode="after")
    def percent(self):
        if self.kind == "percent" and self.amount > 100:
            raise ValueError("Percentage exceeds 100")
        return self


class Code(BaseModel):
    code: str = Field(min_length=1, max_length=100)


@router.post("/cart/coupons")
def apply_coupon(payload: Code, request: Request, db=Depends(get_db)):
    check_origin(request)
    rate_limit(db, "coupon:" + fingerprint(request), 20, 900)
    cart = commerce.get_cart(db, request)
    if not cart:
        raise HTTPException(422, "Seu carrinho está vazio.")
    cart.coupon_codes = list(
        dict.fromkeys([*(cart.coupon_codes or []), payload.code.strip().lower()])
    )
    if len(cart.coupon_codes) > 20:
        raise HTTPException(422, "Limite de cupons atingido.")
    items, _ = commerce.priced_items(db, cart.items)
    if not items:
        raise HTTPException(422, "Seu carrinho está vazio.")
    discounts(db, items, cart.coupon_codes)
    result = commerce.cart_data(db, cart)
    db.commit()
    return result


@router.delete("/cart/coupons/{code}")
def remove_coupon(code: str, request: Request, db=Depends(get_db)):
    check_origin(request)
    cart = commerce.get_cart(db, request)
    if cart:
        cart.coupon_codes = [c for c in cart.coupon_codes or [] if c != code.lower()]
        db.commit()
    return commerce.cart_data(db, cart)


@router.get("/admin/coupons", dependencies=[Depends(require_admin)])
def list_coupons(db=Depends(get_db)):
    return [
        {c.name: getattr(row, c.name) for c in Coupon.__table__.columns}
        for row in db.scalars(select(Coupon).order_by(Coupon.id))
    ]


def write(db, payload, row=None):
    if row and row.code != payload.code.lower():
        raise HTTPException(409, "O código existente não pode ser alterado.")
    if row is None:
        row = Coupon()
        db.add(row)
    row.code = payload.code.lower()
    row.kind = payload.kind
    row.amount = payload.amount
    row.active = payload.active
    row.rules = payload.rules.model_dump(mode="json")
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(409, "Código já utilizado.")
    return {"id": row.id}


@router.post("/admin/coupons", status_code=201, dependencies=[Depends(require_admin)])
def create(payload: CouponEdit, db=Depends(get_db)):
    return write(db, payload)


@router.put("/admin/coupons/{id}", dependencies=[Depends(require_admin)])
def edit(id: int, payload: CouponEdit, db=Depends(get_db)):
    row = db.get(Coupon, id)
    if not row:
        raise HTTPException(404, "Cupom não encontrado.")
    return write(db, payload, row)
