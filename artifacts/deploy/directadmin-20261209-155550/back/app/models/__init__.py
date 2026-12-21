from datetime import datetime, timezone
from decimal import Decimal
from sqlalchemy import (
    Boolean,
    DateTime,
    ForeignKey,
    Integer,
    JSON,
    Numeric,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column
from app.database import Base


def now():
    return datetime.now(timezone.utc).replace(tzinfo=None)


class Page(Base):
    __tablename__ = "opportunity_pages"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    legacy_id: Mapped[int | None] = mapped_column(Integer, unique=True)
    path: Mapped[str] = mapped_column(String(255), unique=True)
    slug: Mapped[str] = mapped_column(String(200))
    title: Mapped[str] = mapped_column(String(255))
    status: Mapped[str] = mapped_column(String(20), index=True)
    kind: Mapped[str] = mapped_column(String(30), default="page")
    template: Mapped[str] = mapped_column(String(100), default="content")
    content: Mapped[str] = mapped_column(Text, default="")
    layout: Mapped[str] = mapped_column(Text, default="")
    seo: Mapped[dict] = mapped_column(JSON, default=dict)
    parent_legacy_id: Mapped[int] = mapped_column(Integer, default=0)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=now, onupdate=now)


class Category(Base):
    __tablename__ = "opportunity_categories"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    legacy_id: Mapped[int | None] = mapped_column(Integer, unique=True)
    slug: Mapped[str] = mapped_column(String(200), unique=True)
    name: Mapped[str] = mapped_column(String(200))
    description: Mapped[str] = mapped_column(Text, default="")
    kind: Mapped[str] = mapped_column(String(30), default="product_cat")
    parent_id: Mapped[int | None] = mapped_column(
        ForeignKey("opportunity_categories.id")
    )


class Course(Base):
    __tablename__ = "opportunity_courses"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    legacy_id: Mapped[int | None] = mapped_column(Integer, unique=True)
    source_key: Mapped[str | None] = mapped_column(String(64), unique=True)
    slug: Mapped[str] = mapped_column(String(200), unique=True)
    title: Mapped[str] = mapped_column(String(255))
    description: Mapped[str] = mapped_column(Text, default="")
    excerpt: Mapped[str] = mapped_column(Text, default="")
    status: Mapped[str] = mapped_column(String(20), default="draft", index=True)
    sku: Mapped[str | None] = mapped_column(String(100), unique=True)
    hours: Mapped[int | None] = mapped_column(Integer)
    price: Mapped[Decimal | None] = mapped_column(Numeric(12, 2))
    regular_price: Mapped[Decimal | None] = mapped_column(Numeric(12, 2))
    image: Mapped[str] = mapped_column(String(500), default="")
    image_alt: Mapped[str] = mapped_column(String(500), default="")
    attributes: Mapped[dict] = mapped_column(JSON, default=dict)
    seo: Mapped[dict] = mapped_column(JSON, default=dict)
    sold_individually: Mapped[bool] = mapped_column(Boolean, default=True)
    virtual: Mapped[bool] = mapped_column(Boolean, default=True)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=now, onupdate=now)


class CourseCategory(Base):
    __tablename__ = "opportunity_course_categories"
    course_id: Mapped[int] = mapped_column(
        ForeignKey("opportunity_courses.id"), primary_key=True
    )
    category_id: Mapped[int] = mapped_column(
        ForeignKey("opportunity_categories.id"), primary_key=True
    )


class PageCategory(Base):
    __tablename__ = "opportunity_page_categories"
    page_id: Mapped[int] = mapped_column(
        ForeignKey("opportunity_pages.id"), primary_key=True
    )
    category_id: Mapped[int] = mapped_column(
        ForeignKey("opportunity_categories.id"), primary_key=True
    )


class Setting(Base):
    __tablename__ = "opportunity_settings"
    key: Mapped[str] = mapped_column(String(100), primary_key=True)
    value: Mapped[dict | list | str] = mapped_column(JSON)
    public: Mapped[bool] = mapped_column(Boolean, default=False)


class Lead(Base):
    __tablename__ = "opportunity_leads"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    legacy_id: Mapped[int | None] = mapped_column(Integer, unique=True)
    request_id: Mapped[str] = mapped_column(String(36), unique=True)
    form_type: Mapped[str] = mapped_column(String(30), index=True)
    data: Mapped[dict] = mapped_column(JSON)
    consent: Mapped[bool] = mapped_column(Boolean)
    source: Mapped[str] = mapped_column(String(500), default="")
    fingerprint: Mapped[str] = mapped_column(String(64), default="")
    status: Mapped[str] = mapped_column(String(30), default="novo")
    notification_status: Mapped[str] = mapped_column(String(30), default="pending")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=now, index=True)


class RateLimit(Base):
    __tablename__ = "opportunity_rate_limits"
    key: Mapped[str] = mapped_column(String(100), primary_key=True)
    attempts: Mapped[list] = mapped_column(JSON, default=list)


class User(Base):
    __tablename__ = "opportunity_users"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    legacy_id: Mapped[int | None] = mapped_column(Integer, unique=True)
    email: Mapped[str] = mapped_column(String(190), unique=True)
    name: Mapped[str] = mapped_column(String(120))
    password_hash: Mapped[str] = mapped_column(String(255))
    role: Mapped[str] = mapped_column(String(20), default="customer")
    active: Mapped[bool] = mapped_column(Boolean, default=False)
    billing: Mapped[dict] = mapped_column(JSON, default=dict)


class Session(Base):
    __tablename__ = "opportunity_sessions"
    token_hash: Mapped[str] = mapped_column(String(64), primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("opportunity_users.id"))
    csrf: Mapped[str] = mapped_column(String(64))
    expires_at: Mapped[datetime] = mapped_column(DateTime, index=True)


class Testimonial(Base):
    __tablename__ = "opportunity_testimonials"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(120))
    description: Mapped[str] = mapped_column(String(500), default="")
    accessible_description: Mapped[str] = mapped_column(String(500), default="")
    video_url: Mapped[str] = mapped_column(String(500))
    image: Mapped[str] = mapped_column(String(500), default="")
    position: Mapped[int] = mapped_column(Integer, default=0)
    status: Mapped[str] = mapped_column(String(20), default="draft")


class Master(Base):
    __tablename__ = "opportunity_masters"
    uf: Mapped[str] = mapped_column(String(2), primary_key=True)
    status: Mapped[str] = mapped_column(String(20), default="neutral")
    authorized: Mapped[bool] = mapped_column(Boolean, default=False)
    data: Mapped[dict] = mapped_column(JSON, default=dict)


class LegacyDefinition(Base):
    __tablename__ = "opportunity_legacy_definitions"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    source: Mapped[str] = mapped_column(String(100))
    legacy_id: Mapped[int] = mapped_column(Integer)
    data: Mapped[dict] = mapped_column(JSON)
    __table_args__ = (UniqueConstraint("source", "legacy_id"),)


class Outbox(Base):
    __tablename__ = "opportunity_outbox"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    event_key: Mapped[str] = mapped_column(String(190), unique=True)
    kind: Mapped[str] = mapped_column(String(40))
    payload: Mapped[dict] = mapped_column(JSON)
    status: Mapped[str] = mapped_column(String(20), default="pending", index=True)
    attempts: Mapped[int] = mapped_column(Integer, default=0)
    available_at: Mapped[datetime] = mapped_column(DateTime, default=now)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=now)


class IntegrationAudit(Base):
    __tablename__ = "opportunity_integration_audit"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    job_id: Mapped[int] = mapped_column(ForeignKey("opportunity_outbox.id"))
    actor_id: Mapped[int] = mapped_column(ForeignKey("opportunity_users.id"))
    request_id: Mapped[str] = mapped_column(String(36), unique=True)
    action: Mapped[str] = mapped_column(String(40))
    previous_status: Mapped[str] = mapped_column(String(20))
    evidence: Mapped[str] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=now)


class UserToken(Base):
    __tablename__ = "opportunity_user_tokens"
    token_hash: Mapped[str] = mapped_column(String(64), primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("opportunity_users.id"))
    expires_at: Mapped[datetime] = mapped_column(DateTime)
    used: Mapped[bool] = mapped_column(Boolean, default=False)


class Cart(Base):
    __tablename__ = "opportunity_carts"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    token_hash: Mapped[str] = mapped_column(String(64), unique=True)
    items: Mapped[list] = mapped_column(JSON, default=list)
    coupon_codes: Mapped[list | None] = mapped_column(JSON, default=list)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=now, onupdate=now)


class Order(Base):
    __tablename__ = "opportunity_orders"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    request_id: Mapped[str] = mapped_column(String(36), unique=True)
    cart_id: Mapped[int] = mapped_column(ForeignKey("opportunity_carts.id"))
    access_hash: Mapped[str] = mapped_column(String(64))
    user_id: Mapped[int | None] = mapped_column(ForeignKey("opportunity_users.id"))
    billing: Mapped[dict] = mapped_column(JSON)
    items: Mapped[list] = mapped_column(JSON)
    total: Mapped[Decimal] = mapped_column(Numeric(12, 2))
    discounts: Mapped[list | None] = mapped_column(JSON, default=list)
    currency: Mapped[str] = mapped_column(String(3), default="BRL")
    status: Mapped[str] = mapped_column(String(30), default="pending")
    payment_id: Mapped[str | None] = mapped_column(String(100), unique=True)
    payment_attempt: Mapped[str | None] = mapped_column(String(36))
    payment_data: Mapped[dict] = mapped_column(JSON, default=dict)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=now)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=now, onupdate=now)


class PaymentEvent(Base):
    __tablename__ = "opportunity_payment_events"
    event_key: Mapped[str] = mapped_column(String(190), primary_key=True)
    order_id: Mapped[int] = mapped_column(ForeignKey("opportunity_orders.id"))
    status: Mapped[str] = mapped_column(String(40))
    received_at: Mapped[datetime] = mapped_column(DateTime, default=now)


class Coupon(Base):
    __tablename__ = "opportunity_coupons"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    code: Mapped[str] = mapped_column(String(100), unique=True)
    kind: Mapped[str] = mapped_column(String(30))
    amount: Mapped[Decimal] = mapped_column(Numeric(12, 2))
    active: Mapped[bool] = mapped_column(Boolean, default=True)
    rules: Mapped[dict] = mapped_column(JSON, default=dict)


class CouponUse(Base):
    __tablename__ = "opportunity_coupon_uses"
    coupon_id: Mapped[int] = mapped_column(
        ForeignKey("opportunity_coupons.id"), primary_key=True
    )
    order_id: Mapped[int] = mapped_column(
        ForeignKey("opportunity_orders.id"), primary_key=True
    )
    customer_hash: Mapped[str] = mapped_column(String(64), index=True)


class NativeForm(Base):
    __tablename__ = "opportunity_forms"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    legacy_id: Mapped[int | None] = mapped_column(Integer, unique=True)
    title: Mapped[str] = mapped_column(String(200))
    enabled: Mapped[bool] = mapped_column(Boolean, default=False)
    definition: Mapped[dict] = mapped_column(JSON)


class FormSubmission(Base):
    __tablename__ = "opportunity_form_submissions"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    form_id: Mapped[int] = mapped_column(ForeignKey("opportunity_forms.id"), index=True)
    request_id: Mapped[str] = mapped_column(String(36), unique=True)
    fields: Mapped[dict] = mapped_column(JSON)
    status: Mapped[str] = mapped_column(String(20), default="unread")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=now)


class BookingEvent(Base):
    __tablename__ = "opportunity_booking_events"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    legacy_id: Mapped[int | None] = mapped_column(Integer, unique=True)
    title: Mapped[str] = mapped_column(String(200))
    calendar_slug: Mapped[str] = mapped_column(String(200))
    slug: Mapped[str] = mapped_column(String(200))
    enabled: Mapped[bool] = mapped_column(Boolean, default=False)
    timezone: Mapped[str] = mapped_column(String(100), default="America/Sao_Paulo")
    duration: Mapped[int] = mapped_column(Integer, default=30)
    notice_minutes: Mapped[int] = mapped_column(Integer, default=240)
    range_days: Mapped[int] = mapped_column(Integer, default=60)
    capacity: Mapped[int] = mapped_column(Integer, default=1)
    schedule: Mapped[dict] = mapped_column(JSON)
    __table_args__ = (UniqueConstraint("calendar_slug", "slug"),)


class Booking(Base):
    __tablename__ = "opportunity_bookings"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    event_id: Mapped[int] = mapped_column(
        ForeignKey("opportunity_booking_events.id"), index=True
    )
    request_id: Mapped[str] = mapped_column(String(36), unique=True)
    start_at: Mapped[datetime] = mapped_column(DateTime, index=True)
    end_at: Mapped[datetime] = mapped_column(DateTime)
    name: Mapped[str] = mapped_column(String(120))
    email: Mapped[str] = mapped_column(String(190))
    phone: Mapped[str] = mapped_column(String(30))
    status: Mapped[str] = mapped_column(String(20), default="scheduled")
    revision: Mapped[int] = mapped_column(Integer, default=1)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=now)
