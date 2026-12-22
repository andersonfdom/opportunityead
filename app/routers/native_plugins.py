from datetime import date, datetime, time
from typing import Literal
from uuid import UUID
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError
from fastapi import APIRouter, Depends, HTTPException, Request, Query
from fastapi.responses import Response
from pydantic import BaseModel, ConfigDict, Field, EmailStr, field_validator
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from app.database import get_db
from app.models import NativeForm, FormSubmission, BookingEvent, Booking, Outbox, now
from app.services import native_forms, booking
from app.schemas.native_forms import FormDefinition
from app.services.security import (
    challenge,
    verify_challenge,
    check_origin,
    fingerprint,
    rate_limit,
    require_admin,
    optional_user,
)

router = APIRouter(prefix="/api", tags=["Formulários legados e agenda"])


def form_data(row):
    return {
        "id": row.id,
        "legacy_id": row.legacy_id,
        "title": row.title,
        "enabled": row.enabled,
        "definition": row.definition,
    }


@router.get("/native-forms/{id}")
def public_form(id: int, db=Depends(get_db)):
    row = db.get(NativeForm, id)
    if not row or not row.enabled:
        raise HTTPException(404, "Formulário não disponível.")
    return {**form_data(row), "csrf": challenge(f"native-form:{id}")}


class FormInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    request_id: UUID
    csrf: str = Field(max_length=250)
    fields: dict[str, str] = Field(max_length=100)
    company_website: str = Field(default="", max_length=250)


@router.post("/native-forms/{id}/submissions", status_code=201)
def submit_form(id: int, payload: FormInput, request: Request, db=Depends(get_db)):
    row = db.get(NativeForm, id)
    if not row or not row.enabled:
        raise HTTPException(404, "Formulário não disponível.")
    check_origin(request)
    verify_challenge(payload.csrf, f"native-form:{id}")
    result = {
        "message": row.definition["confirmation"],
        "hide_form": row.definition.get("hide_form", True),
    }
    if payload.company_website:
        return result
    previous = db.scalar(
        select(FormSubmission).where(
            FormSubmission.request_id == str(payload.request_id)
        )
    )
    if previous:
        if previous.form_id != id:
            raise HTTPException(409, "Solicitação já utilizada.")
        return {**result,"protocol":previous.id,"title":row.title}
    rate_limit(db, f"native-form:{id}:" + fingerprint(request))
    data = native_forms.validate(row.definition, payload.fields)
    submission=FormSubmission(form_id=id, request_id=str(payload.request_id), fields=data)
    db.add(submission)
    try:
        db.flush()
        db.add(Outbox(event_key=f"native-form:{submission.id}",kind="native_form_notification",payload={"submission_id":submission.id}))
        db.commit()
    except IntegrityError:
        db.rollback()
        previous = db.scalar(
            select(FormSubmission).where(
                FormSubmission.request_id == str(payload.request_id)
            )
        )
        if not previous or previous.form_id != id:
            raise HTTPException(409, "Solicitação já utilizada.")
        return {**result,"protocol":previous.id,"title":row.title}
    return {**result,"protocol":submission.id,"title":row.title}


@router.get("/admin/native-forms", dependencies=[Depends(require_admin)])
def forms(db=Depends(get_db)):
    return [
        form_data(r) for r in db.scalars(select(NativeForm).order_by(NativeForm.id))
    ]


class FormConfiguration(BaseModel):
    model_config = ConfigDict(extra="forbid")
    enabled: bool
    title: str = Field(min_length=1, max_length=200)
    definition: FormDefinition | None = None


@router.put("/admin/native-forms/{id}", dependencies=[Depends(require_admin)])
def configure_form(id: int, payload: FormConfiguration, db=Depends(get_db)):
    row = db.get(NativeForm, id)
    if not row:
        raise HTTPException(404, "Formulário não encontrado.")
    row.enabled, row.title = payload.enabled, payload.title
    if payload.definition is not None:
        row.definition = payload.definition.model_dump()
    db.commit()
    return form_data(row)


@router.get(
    "/admin/native-forms/{id}/submissions", dependencies=[Depends(require_admin)]
)
def submissions(id: int, page: int = Query(1, ge=1), db=Depends(get_db)):
    return [
        {"id": r.id, "fields": r.fields, "status": r.status, "created_at": r.created_at}
        for r in db.scalars(
            select(FormSubmission)
            .where(FormSubmission.form_id == id)
            .order_by(FormSubmission.id.desc())
            .offset((page - 1) * 50)
            .limit(50)
        )
    ]


class SubmissionStatus(BaseModel):
    status: Literal["read", "unread", "spam", "archived"]


@router.patch(
    "/admin/native-form-submissions/{id}", dependencies=[Depends(require_admin)]
)
def submission_status(id: int, payload: SubmissionStatus, db=Depends(get_db)):
    row = db.get(FormSubmission, id)
    if not row:
        raise HTTPException(404, "Envio não encontrado.")
    row.status = payload.status
    db.commit()
    return {"status": row.status}


@router.get("/booking/events")
def booking_events(
    host: str = Query(..., max_length=200),
    event: str = Query("", max_length=200),
    db=Depends(get_db),
):
    statement = select(BookingEvent).where(
        BookingEvent.calendar_slug == host, BookingEvent.enabled.is_(True)
    )
    if event:
        statement = statement.where(BookingEvent.slug == event)
    rows = list(db.scalars(statement))
    if not rows:
        raise HTTPException(404, "Agenda não disponível.")
    return [
        {**booking.event_data(r), "csrf": challenge(f"booking:{r.id}")} for r in rows
    ]


@router.get("/booking/events/{id}/slots")
def available_slots(id: int, day: date, db=Depends(get_db)):
    event = db.get(BookingEvent, id)
    if not event or not event.enabled:
        raise HTTPException(404, "Agenda não disponível.")
    return {
        "day": day,
        "timezone": event.timezone,
        "slots": booking.slots(db, event, day),
    }


class BookInput(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    request_id: UUID
    csrf: str = Field(max_length=250)
    start_at: datetime
    name: str = Field(min_length=1, max_length=120)
    email: EmailStr
    phone: str = Field(min_length=8, max_length=30)
    company_website: str = Field(default="", max_length=250)


@router.post("/booking/events/{id}/bookings", status_code=201)
def create_booking(id: int, payload: BookInput, request: Request, db=Depends(get_db)):
    check_origin(request)
    verify_challenge(payload.csrf, f"booking:{id}")
    if payload.company_website:
        raise HTTPException(422, "Não foi possível agendar.")
    rate_limit(db, "booking:" + fingerprint(request), 10)
    event = db.scalar(
        select(BookingEvent).where(BookingEvent.id == id).with_for_update()
    )
    if not event or not event.enabled:
        raise HTTPException(404, "Agenda não disponível.")
    previous = db.scalar(
        select(Booking).where(Booking.request_id == str(payload.request_id))
    )
    if previous:
        if (
            previous.event_id != id
            or previous.email != str(payload.email)
            or previous.name != payload.name
        ):
            raise HTTPException(409, "Solicitação já utilizada.")
        return booking.booking_data(db, previous)
    start, end = booking.reserve_time(db, event, payload.start_at)
    row = Booking(
        event_id=id,
        request_id=str(payload.request_id),
        start_at=start,
        end_at=end,
        name=payload.name,
        email=str(payload.email),
        phone=payload.phone,
    )
    db.add(row)
    try:
        db.flush()
        booking.notify(db, row, "created")
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(409, "Solicitação já utilizada. Consulte seu agendamento.")
    return booking.booking_data(db, row)


def owned_booking(id, request, db):
    return booking.authorize(db, id, request.headers.get("x-booking-token", ""))


@router.get("/booking/bookings/{id}")
def get_booking(id: int, request: Request, db=Depends(get_db)):
    return booking.booking_data(db, owned_booking(id, request, db))


class BookingChange(BaseModel):
    action: Literal["cancel", "reschedule"]
    start_at: datetime | None = None


def change_booking(db, row, payload):
    event = db.scalar(
        select(BookingEvent).where(BookingEvent.id == row.event_id).with_for_update()
    )
    db.refresh(row)
    if payload.action == "cancel":
        if row.status == "cancelled":
            return booking.booking_data(db, row)
        row.status = "cancelled"
    else:
        if (
            not event.enabled
            or row.status != "scheduled"
            or not payload.start_at
            or row.start_at <= now()
        ):
            raise HTTPException(409, "Este agendamento não permite remarcação.")
        row.start_at, row.end_at = booking.reserve_time(
            db, event, payload.start_at, exclude=row.id
        )
    row.revision += 1
    booking.notify(db, row, payload.action)
    db.commit()
    return booking.booking_data(db, row)


@router.patch("/booking/bookings/{id}")
def update_booking(
    id: int, payload: BookingChange, request: Request, db=Depends(get_db)
):
    check_origin(request)
    return change_booking(db, owned_booking(id, request, db), payload)


@router.get("/booking/bookings/{id}/calendar")
def booking_calendar(id: int, request: Request, db=Depends(get_db)):
    row = owned_booking(id, request, db)
    return Response(
        booking.calendar_file(db, row),
        media_type="text/calendar",
        headers={
            "Content-Disposition": "attachment; filename=opportunity-agendamento.ics"
        },
    )


@router.get("/admin/booking/events", dependencies=[Depends(require_admin)])
def admin_events(db=Depends(get_db)):
    return [
        {
            **booking.event_data(r),
            "enabled": r.enabled,
            "capacity": r.capacity,
            "schedule": booking.normalize_schedule(r.schedule),
        }
        for r in db.scalars(select(BookingEvent))
    ]


class SlotWindow(BaseModel):
    start: str = Field(pattern=r"^\d{2}:\d{2}$")
    end: str = Field(pattern=r"^\d{2}:\d{2}$")


class DaySchedule(BaseModel):
    enabled: bool
    slots: list[SlotWindow] = Field(max_length=10)


class EventConfiguration(BaseModel):
    model_config = ConfigDict(extra="forbid")
    title: str = Field(min_length=1, max_length=200)
    enabled: bool
    timezone: str = Field(max_length=100)
    duration: int = Field(ge=5, le=480)
    notice_minutes: int = Field(ge=0, le=525600)
    range_days: int = Field(ge=1, le=730)
    capacity: int = Field(ge=1, le=100)
    weekly: dict[str, DaySchedule]
    overrides: dict[str, DaySchedule] = Field(default_factory=dict, max_length=100)

    @field_validator("timezone")
    @classmethod
    def zone(cls, value):
        try:
            ZoneInfo(value)
        except (ZoneInfoNotFoundError, ValueError):
            raise ValueError("Fuso inválido")
        return value


@router.put("/admin/booking/events/{id}", dependencies=[Depends(require_admin)])
def configure_event(id: int, payload: EventConfiguration, db=Depends(get_db)):
    row = db.scalar(select(BookingEvent).where(BookingEvent.id == id).with_for_update())
    if not row:
        raise HTTPException(404, "Agenda não encontrada.")
    if set(payload.weekly) != {"mon", "tue", "wed", "thu", "fri", "sat", "sun"}:
        raise HTTPException(422, "Informe os sete dias da semana.")
    try:
        for key in payload.overrides:
            date.fromisoformat(key)
        for day in [*payload.weekly.values(), *payload.overrides.values()]:
            windows = sorted(
                (time.fromisoformat(s.start), time.fromisoformat(s.end))
                for s in day.slots
            )
            if any(a >= b for a, b in windows) or any(
                windows[i][1] > windows[i + 1][0] for i in range(len(windows) - 1)
            ):
                raise ValueError()
    except ValueError:
        raise HTTPException(422, "Intervalos inválidos ou sobrepostos.")
    data = payload.model_dump()
    row.schedule = {"weekly": data.pop("weekly"), "overrides": data.pop("overrides")}
    for key, value in data.items():
        setattr(row, key, value)
    db.commit()
    return {"status": "ok"}


@router.get("/admin/booking/bookings", dependencies=[Depends(require_admin)])
def list_bookings(page: int = Query(1, ge=1), db=Depends(get_db)):
    return [
        {
            k: getattr(r, k)
            for k in [
                "id",
                "event_id",
                "start_at",
                "end_at",
                "name",
                "email",
                "phone",
                "status",
            ]
        }
        for r in db.scalars(
            select(Booking)
            .order_by(Booking.start_at.desc())
            .offset((page - 1) * 50)
            .limit(50)
        )
    ]


@router.patch("/admin/booking/bookings/{id}", dependencies=[Depends(require_admin)])
def admin_change_booking(id: int, payload: BookingChange, db=Depends(get_db)):
    row = db.get(Booking, id)
    if not row:
        raise HTTPException(404, "Agendamento não encontrado.")
    return change_booking(db, row, payload)
