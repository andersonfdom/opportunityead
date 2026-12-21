"""Concurrent booking writes only in the explicitly named local validation database."""

import json
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from pathlib import Path
from threading import Barrier
from uuid import uuid4
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, select, func
from sqlalchemy.engine import make_url
from sqlalchemy.orm import sessionmaker
from app.main import app
from app.database import Base, get_db
from app.models import BookingEvent, Booking
from app.services.security import challenge

ROOT = Path(__file__).resolve().parents[1]
state = json.loads(
    (ROOT / "artifacts/private/mysql-validation/current.json").read_text(
        encoding="utf-8"
    )
)
url = make_url(state["url"])
if url.host != "127.0.0.1" or not url.database.startswith("opportunity_restore_"):
    raise RuntimeError("Only isolated local MySQL is permitted")
engine = create_engine(url, hide_parameters=True, pool_pre_ping=True)
Base.metadata.create_all(engine)
factory = sessionmaker(bind=engine, expire_on_commit=False)
weekly = {
    day: {"enabled": True, "slots": [{"start": "11:00", "end": "12:00"}]}
    for day in ["mon", "tue", "wed", "thu", "fri", "sat", "sun"]
}
with factory.begin() as db:
    event = BookingEvent(
        title="Validação isolada",
        calendar_slug="qa-" + uuid4().hex,
        slug="30min",
        enabled=True,
        duration=30,
        timezone="America/Sao_Paulo",
        notice_minutes=0,
        range_days=60,
        capacity=1,
        schedule={"weekly": weekly, "overrides": {}},
    )
    db.add(event)
    db.flush()
    id = event.id


def dependency():
    with factory() as db:
        yield db


app.dependency_overrides[get_db] = dependency
day = (datetime.now(timezone.utc) + timedelta(days=2)).date().isoformat()
start = day + "T11:00:00-03:00"
barrier = Barrier(2)


def attempt(index):
    with TestClient(app, raise_server_exceptions=False) as client:
        barrier.wait(timeout=10)
        response = client.post(
            f"/api/booking/events/{id}/bookings",
            json={
                "request_id": str(uuid4()),
                "csrf": challenge(f"booking:{id}"),
                "start_at": start,
                "name": f"Validação {index}",
                "email": f"validation{index}@example.com",
                "phone": "11999999999",
            },
        )
        return response.status_code


try:
    with ThreadPoolExecutor(max_workers=2) as pool:
        statuses = list(pool.map(attempt, [1, 2]))
    with factory() as db:
        count = db.scalar(
            select(func.count()).select_from(Booking).where(Booking.event_id == id)
        )
    report = {
        "parallel_requests": 2,
        "statuses": sorted(statuses),
        "reservations": count,
        "capacity": 1,
        "protected_database_writes": 0,
        "passed": sorted(statuses) == [201, 409] and count == 1,
    }
    (ROOT / "docs/audit/mysql-concurrency.json").write_text(
        json.dumps(report, indent=2), encoding="utf-8"
    )
    print(json.dumps(report))
    if not report["passed"]:
        raise SystemExit(1)
finally:
    app.dependency_overrides.clear()
    engine.dispose()
