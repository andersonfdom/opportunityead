"""WooCommerce monetary rules for the migrated virtual, tax-free catalog."""

from datetime import date
from decimal import Decimal, ROUND_HALF_UP
from fnmatch import fnmatchcase
from fastapi import HTTPException
from sqlalchemy import select, func
from app.models import Coupon, CouponUse, Course, CourseCategory, Order
from app.services.security import digest


def cents(value):
    return int(
        (Decimal(str(value)) * 100).quantize(Decimal("1"), rounding=ROUND_HALF_UP)
    )


def money(value):
    return str(Decimal(value) / 100)


def discounts(db, items, codes, email="", reserve=False):
    codes = list(dict.fromkeys(code.strip().lower() for code in codes))
    coupons = (
        list(
            db.scalars(
                select(Coupon)
                .where(Coupon.code.in_(codes))
                .order_by(Coupon.id)
                .with_for_update()
            )
        )
        if codes
        else []
    )
    if len(coupons) != len(codes):
        raise HTTPException(422, "Cupom inválido.")
    subtotal = sum(cents(item["subtotal"]) for item in items)
    remaining = {item["course_id"]: cents(item["subtotal"]) for item in items}
    courses = {item["course_id"]: db.get(Course, item["course_id"]) for item in items}
    categories = {
        id: set(
            db.scalars(
                select(CourseCategory.category_id).where(CourseCategory.course_id == id)
            )
        )
        for id in courses
    }
    output = []
    for coupon in sorted(coupons, key=lambda c: codes.index(c.code)):
        rules = coupon.rules

        def reject(message="Este cupom não pode ser usado neste pedido."):
            raise HTTPException(422, message)

        if not coupon.active or (
            rules.get("expires") and date.fromisoformat(rules["expires"]) < date.today()
        ):
            reject("Cupom inválido ou expirado.")
        if rules.get("individual_use") and len(codes) > 1:
            reject("Este cupom deve ser usado sozinho.")
        if subtotal < cents(rules.get("minimum", "0")) or (
            rules.get("maximum") and subtotal > cents(rules["maximum"])
        ):
            reject("O total não atende aos limites do cupom.")
        if (
            email
            and rules.get("emails")
            and not any(
                fnmatchcase(email.lower(), pattern.lower())
                for pattern in rules["emails"]
            )
        ):
            reject()
        used = (
            select(func.count())
            .select_from(CouponUse)
            .join(Order)
            .where(
                CouponUse.coupon_id == coupon.id,
                Order.status.not_in(["failed", "cancelled"]),
            )
        )
        if rules.get("usage_limit") and db.scalar(used) >= rules["usage_limit"]:
            reject("Limite de uso do cupom atingido.")
        if (
            email
            and rules.get("per_customer")
            and db.scalar(used.where(CouponUse.customer_hash == digest(email.lower())))
            >= rules["per_customer"]
        ):
            reject("Limite de uso por cliente atingido.")
        eligible = []
        for item in sorted(items, key=lambda i: cents(i["unit_price"]), reverse=True):
            id = item["course_id"]
            course = courses[id]
            if rules.get("product_ids") and id not in rules["product_ids"]:
                continue
            if id in rules.get("exclude_product_ids", []):
                continue
            if rules.get("category_ids") and not categories[id].intersection(
                rules["category_ids"]
            ):
                continue
            if categories[id].intersection(rules.get("exclude_category_ids", [])):
                continue
            if (
                rules.get("exclude_sale")
                and course.regular_price
                and course.price < course.regular_price
            ):
                continue
            eligible.append(item)
        if not eligible:
            reject()
        before = sum(remaining.values())
        limit = rules.get("limit_items") or sum(i["quantity"] for i in eligible)
        if coupon.kind == "fixed_cart":
            available = cents(coupon.amount)
            while available > 0:
                usable = [i for i in eligible if remaining[i["course_id"]] > 0]
                if not usable:
                    break
                count = sum(i["quantity"] for i in usable)
                per = max(1, available // count)
                for item in usable:
                    id = item["course_id"]
                    value = min(remaining[id], per * item["quantity"], available)
                    remaining[id] -= value
                    available -= value
                    if not available:
                        break
        else:
            percentage_base = 0
            applied = 0
            for item in eligible:
                qty = min(limit, item["quantity"])
                limit -= qty
                if not qty:
                    break
                id = item["course_id"]
                base = cents(item["unit_price"]) * qty
                percentage_base += base
                value = (
                    int(Decimal(base) * coupon.amount / 100)
                    if coupon.kind == "percent"
                    else cents(coupon.amount) * qty
                )
                value = min(value, remaining[id])
                remaining[id] -= value
                applied += value
            if coupon.kind == "percent":
                expected = int(
                    (Decimal(percentage_base) * coupon.amount / 100).quantize(
                        Decimal("1"), rounding=ROUND_HALF_UP
                    )
                )
                for item in eligible:
                    if applied >= expected:
                        break
                    id = item["course_id"]
                    if remaining[id]:
                        remaining[id] -= 1
                        applied += 1
        amount = before - sum(remaining.values())
        output.append({"id": coupon.id, "code": coupon.code, "amount": money(amount)})
    return output, Decimal(sum(remaining.values())) / 100


def reserve(db, order, discounts):
    for discount in discounts:
        db.add(
            CouponUse(
                coupon_id=discount["id"],
                order_id=order.id,
                customer_hash=digest(order.billing["email"].lower()),
            )
        )
