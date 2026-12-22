import hashlib
import hmac
from datetime import date, datetime, time, timedelta, timezone
from zoneinfo import ZoneInfo
from fastapi import HTTPException
from sqlalchemy import select, func
from app.config import APP_SECRET
from app.models import Booking, BookingEvent, Outbox, now


def normalize_schedule(schedule):
    """PHP indexed arrays are decoded as mappings by the inert source reader."""
    result = {}
    for group in ("weekly", "overrides"):
        result[group] = {}
        for day, settings in schedule.get(group, {}).items():
            windows = settings.get("slots", [])
            if isinstance(windows, dict):
                windows = [
                    windows[key] for key in sorted(windows, key=lambda v: int(v))
                ]
            result[group][day] = {**settings, "slots": windows}
    return result


def utc(value):
    if value.tzinfo is None:
        raise HTTPException(422, "Informe data e horário com fuso.")
    return value.astimezone(timezone.utc).replace(tzinfo=None)


def token(row):
    return hmac.new(
        APP_SECRET.encode(),
        f"booking:{row.id}:{row.request_id}".encode(),
        hashlib.sha256,
    ).hexdigest()


def authorize(db, id, supplied):
    row = db.get(Booking, id)
    if not row or not hmac.compare_digest(token(row), supplied):
        raise HTTPException(404, "Agendamento não encontrado.")
    return row


def event_data(row):
    return {
        k: getattr(row, k)
        for k in [
            "id",
            "title",
            "calendar_slug",
            "slug",
            "duration",
            "timezone",
            "range_days",
            "notice_minutes",
        ]
    }


def slots(db, event, day, exclude=None, current=None):
    current = current or now()
    zone = ZoneInfo(event.timezone)
    local_today = current.replace(tzinfo=timezone.utc).astimezone(zone).date()
    if day < local_today or day > local_today + timedelta(days=event.range_days):
        return []
    schedule = normalize_schedule(event.schedule)
    weekly = schedule["weekly"]
    config = weekly.get(
        ["mon", "tue", "wed", "thu", "fri", "sat", "sun"][day.weekday()], {}
    )
    config = schedule["overrides"].get(day.isoformat(), config)
    if not config.get("enabled"):
        return []
    output = []
    for window in config.get("slots", []):
        cursor = datetime.combine(day, time.fromisoformat(window["start"]), zone)
        end = datetime.combine(day, time.fromisoformat(window["end"]), zone)
        while cursor + timedelta(minutes=event.duration) <= end:
            start_at = utc(cursor)
            end_at = start_at + timedelta(minutes=event.duration)
            if start_at >= current + timedelta(minutes=event.notice_minutes):
                statement = (
                    select(func.count())
                    .select_from(Booking)
                    .where(
                        Booking.event_id == event.id,
                        Booking.status == "scheduled",
                        Booking.start_at < end_at,
                        Booking.end_at > start_at,
                    )
                )
                if exclude:
                    statement = statement.where(Booking.id != exclude)
                if db.scalar(statement) < event.capacity:
                    output.append(cursor.isoformat())
            cursor += timedelta(minutes=event.duration)
    return sorted(set(output))


def reserve_time(db, event, start, exclude=None):
    start_at = utc(start)
    local = start.astimezone(ZoneInfo(event.timezone))
    available = slots(db, event, local.date(), exclude=exclude)
    if start_at not in {utc(datetime.fromisoformat(s)) for s in available}:
        raise HTTPException(409, "Horário indisponível. Escolha outro horário.")
    return start_at, start_at + timedelta(minutes=event.duration)


def notify(db, row, action):
    db.add(
        Outbox(
            event_key=f"booking:{row.id}:{row.revision}",
            kind="booking_notification",
            payload={"booking_id": row.id, "revision": row.revision, "action": action},
        )
    )


def booking_data(db, row):
    event = db.get(BookingEvent, row.event_id)
    return {
        "id": row.id,
        "event": event_data(event),
        "start_at": row.start_at.isoformat() + "Z",
        "end_at": row.end_at.isoformat() + "Z",
        "status": row.status,
        "name": row.name,
        "email": row.email,
        "phone": row.phone,
        "access_token": token(row),
    }


def calendar_file(db, row):
    event = db.get(BookingEvent, row.event_id)

    def escaped(value):
        return (
            value.replace("\\", "\\\\")
            .replace("\r", "")
            .replace("\n", "\\n")
            .replace(",", "\\,")
            .replace(";", "\\;")
        )

    lines = [
        "BEGIN:VCALENDAR",
        "VERSION:2.0",
        "PRODID:-//Opportunity EAD//Agenda//PT",
        "BEGIN:VEVENT",
        f"UID:opportunity-booking-{row.id}",
        "DTSTAMP:" + now().strftime("%Y%m%dT%H%M%SZ"),
        "DTSTART:" + row.start_at.strftime("%Y%m%dT%H%M%SZ"),
        "DTEND:" + row.end_at.strftime("%Y%m%dT%H%M%SZ"),
        "SUMMARY:" + escaped(event.title),
        "STATUS:" + ("CANCELLED" if row.status == "cancelled" else "CONFIRMED"),
        f"SEQUENCE:{row.revision}",
        "END:VEVENT",
        "END:VCALENDAR",
    ]
    return "\r\n".join(lines) + "\r\n"
