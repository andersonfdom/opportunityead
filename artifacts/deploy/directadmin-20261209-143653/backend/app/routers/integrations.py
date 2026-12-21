import os
from uuid import UUID
from decimal import Decimal
from typing import Literal
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field, ConfigDict
from sqlalchemy import select
from app.config import INTEGRATIONS_ENABLED
from app.database import get_db
from app.models import Order, Outbox, IntegrationAudit, now
from app.services.security import require_admin, digest
from app.services.commerce import mp_request, apply_payment, order_data, payment_configured

router = APIRouter(
    prefix="/api/admin", tags=["Integrações"], dependencies=[Depends(require_admin)]
)


@router.get("/integrations")
def configuration():
    return {
        "enabled": INTEGRATIONS_ENABLED,
        "payment_configured": payment_configured(),
        "payment_sandbox": os.getenv("MERCADO_PAGO_SANDBOX", "true").lower() == "true",
        "escola_configured": bool(
            os.getenv("ESCOLA_API_URL") and os.getenv("ESCOLA_API_TOKEN")
        ),
        "smtp_configured": bool(os.getenv("SMTP_HOST") and os.getenv("SMTP_FROM")),
    }


class SyncRequest(BaseModel):
    request_id: UUID


@router.post("/integrations/escola/sync", status_code=202)
def sync(payload: SyncRequest, db=Depends(get_db)):
    if not INTEGRATIONS_ENABLED or not os.getenv("ESCOLA_API_TOKEN"):
        raise HTTPException(503, "Configure e habilite o ambiente de homologação.")
    key = "catalog-sync:" + str(payload.request_id)
    row = db.scalar(select(Outbox).where(Outbox.event_key == key))
    if not row:
        row = Outbox(event_key=key, kind="catalog_sync", payload={})
        db.add(row)
        db.commit()
    return {"job_id": row.id, "status": row.status}


class OrderAction(BaseModel):
    action: Literal["refresh", "cancel", "refund"]
    request_id: UUID
    amount: Decimal | None = Field(default=None, gt=0, max_digits=12, decimal_places=2)


@router.post("/orders/{id}/action")
def action(id: int, payload: OrderAction, db=Depends(get_db)):
    order = db.scalar(select(Order).where(Order.id == id).with_for_update())
    if not order:
        raise HTTPException(404, "Pedido não encontrado.")
    if not order.payment_id:
        if payload.action != "refresh":
            raise HTTPException(
                409,
                "Consulte e reconcilie o pagamento antes de cancelar ou reembolsar.",
            )
        found = mp_request(
            "GET", f"/v1/payments/search?external_reference={order.id}&limit=50"
        )
        records = found.get("results", [])
        if found.get("paging", {}).get("total", len(records)) > len(records):
            raise HTTPException(
                409, "Há múltiplas tentativas. Confira o pedido no provedor."
            )
        matches = [
            p
            for p in records
            if p.get("metadata", {}).get("opportunity_request_id") == order.request_id
        ]
        if len(matches) != 1:
            raise HTTPException(
                409,
                "Não foi identificado um único pagamento desta tentativa. Confira no provedor; nenhuma cobrança foi criada.",
            )
        record = mp_request("GET", "/v1/payments/" + str(matches[0]["id"]))
    else:
        record = mp_request("GET", "/v1/payments/" + order.payment_id)
    apply_payment(db, order, record)
    db.flush()
    if payload.action == "cancel":
        if record.get("status") not in {
            "in_process",
            "pending",
            "authorized",
            "cancelled",
        }:
            raise HTTPException(
                409, "Este pagamento não permite cancelamento; avalie o reembolso."
            )
        if record.get("status") != "cancelled":
            record = mp_request(
                "PUT", "/v1/payments/" + order.payment_id, {"status": "cancelled"}
            )
    elif payload.action == "refund":
        if record.get("status") not in {"approved", "refunded"}:
            raise HTTPException(409, "Este pagamento não permite reembolso.")
        if record.get("status") != "refunded":
            body = {"amount": float(payload.amount)} if payload.amount else {}
            mp_request(
                "POST",
                "/v1/payments/" + order.payment_id + "/refunds",
                body,
                digest("refund:" + str(id) + ":" + str(payload.request_id)),
            )
            record = mp_request("GET", "/v1/payments/" + order.payment_id)
    apply_payment(db, order, record)
    db.commit()
    return order_data(order)


class JobResolution(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    request_id: UUID
    action: Literal["confirmed_sent", "retry_confirmed_absent"]
    evidence: str = Field(min_length=20, max_length=2000)


@router.post("/jobs/{id}/resolve")
def resolve_job(
    id: int, payload: JobResolution, actor=Depends(require_admin), db=Depends(get_db)
):
    # The worker holds this same row lock while processing. A live attempt must
    # finish before an operator can resolve a crashed/ambiguous attempt.
    row = db.scalar(select(Outbox).where(Outbox.id == id).with_for_update())
    if not row:
        raise HTTPException(404, "Operação não encontrada.")
    previous = db.scalar(
        select(IntegrationAudit).where(
            IntegrationAudit.request_id == str(payload.request_id)
        )
    )
    if previous:
        if (
            previous.job_id != id
            or previous.action != payload.action
            or previous.evidence != payload.evidence
        ):
            raise HTTPException(409, "Solicitação já utilizada.")
        return {"status": row.status}
    if row.status not in {"running", "needs_review"}:
        raise HTTPException(409, "A operação não está aguardando conciliação.")
    db.add(
        IntegrationAudit(
            job_id=id,
            actor_id=actor.id,
            request_id=str(payload.request_id),
            action=payload.action,
            previous_status=row.status,
            evidence=payload.evidence,
        )
    )
    row.status = "sent" if payload.action == "confirmed_sent" else "pending"
    row.available_at = now()
    db.commit()
    return {"status": row.status}


@router.get("/jobs/{id}/history")
def job_history(id: int, db=Depends(get_db)):
    return [
        {
            "action": r.action,
            "previous_status": r.previous_status,
            "evidence": r.evidence,
            "actor_id": r.actor_id,
            "created_at": r.created_at,
        }
        for r in db.scalars(
            select(IntegrationAudit)
            .where(IntegrationAudit.job_id == id)
            .order_by(IntegrationAudit.id)
        )
    ]
