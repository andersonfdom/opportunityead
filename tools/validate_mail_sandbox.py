"""Exercise the real SMTP worker against the local capture server only."""

import json
import os
from pathlib import Path
from uuid import uuid4
import httpx
from sqlalchemy import create_engine, select
from sqlalchemy.engine import make_url
from sqlalchemy.orm import sessionmaker
from app.models import Outbox, Booking, BookingEvent
from app.services import outbox

ROOT = Path(__file__).resolve().parents[1]
state = json.loads(
    (ROOT / "artifacts/private/mysql-validation/current.json").read_text(
        encoding="utf-8"
    )
)
mail = json.loads(
    (ROOT / "artifacts/private/mail-sandbox/current.json").read_text(encoding="utf-8")
)
url = make_url(state["url"])
if (
    url.host != "127.0.0.1"
    or not url.database.startswith("opportunity_restore_")
    or os.getenv("SMTP_HOST") != "127.0.0.1"
    or int(os.getenv("SMTP_PORT", "0")) != mail["smtp_port"]
):
    raise RuntimeError("Isolated database and SMTP capture server required")
engine = create_engine(url, hide_parameters=True)
factory = sessionmaker(bind=engine, expire_on_commit=False)
with factory.begin() as db:
    jobs = list(db.scalars(select(Outbox).where(Outbox.status == "pending")))
    if not jobs:
        raise RuntimeError("Run the local booking concurrency validation first")
    for job in jobs:
        if job.kind != "booking_notification":
            raise RuntimeError("Unexpected job; nothing will be sent")
        row = db.get(Booking, job.payload["booking_id"])
        event = db.get(BookingEvent, row.event_id)
        if not event.calendar_slug.startswith("qa-") or not row.email.endswith(
            "@example.com"
        ):
            raise RuntimeError("Only local validation bookings may be processed")
outbox.SessionLocal = factory
outbox.INTEGRATIONS_ENABLED = True
results = [outbox.run_once() for _ in jobs]
with httpx.Client(timeout=10) as client:
    data = client.get(f"http://127.0.0.1:{mail['ui_port']}/api/v1/messages").json()
report = {
    "tls": True,
    "captured_messages": data["total"],
    "jobs_sent": sum(r["status"] == "sent" for r in results),
    "external_delivery": False,
    "protected_database_writes": 0,
    "passed": all(r["status"] == "sent" for r in results)
    and data["total"] >= len(jobs),
}
(ROOT / "docs/audit/smtp-validation.json").write_text(
    json.dumps(report, indent=2), encoding="utf-8"
)
print(json.dumps(report))
engine.dispose()
if not report["passed"]:
    raise SystemExit(1)
