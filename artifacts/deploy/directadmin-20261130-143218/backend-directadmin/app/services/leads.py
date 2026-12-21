import json
import re
from pathlib import Path
from html import unescape
from uuid import UUID
from email_validator import validate_email, EmailNotValidError
from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from app.models import Lead, Outbox
from app.services.security import (
    rate_limit,
    fingerprint,
    verify_challenge,
    check_origin,
)

FORMS = json.loads(
    (Path(__file__).resolve().parents[1] / "data/forms.json").read_text(
        encoding="utf-8-sig"
    )
)


def validate_fields(kind, fields):
    if kind not in FORMS:
        raise HTTPException(404, "Formulário não encontrado.")
    clean = {}
    errors = []
    for key, rule in FORMS[kind]["fields"].items():
        value = unescape(re.sub(r"<[^>]*>", "", str(fields.get(key, "")))).strip()
        value = "".join(c for c in value if c in "\n\t" or ord(c) >= 32)
        field_type = rule.get("type", "text")
        if field_type != "textarea":
            value = re.sub(r"\s+", " ", value)
        if len(value) > rule.get("max", 255):
            errors.append({"field": key, "message": "Excede o tamanho permitido."})
            continue
        invalid = bool(rule.get("required") and not value)
        if value and field_type == "email":
            try:
                value = validate_email(value, check_deliverability=False).normalized
            except EmailNotValidError:
                invalid = True
        elif value and field_type == "tel":
            value = re.sub(r"[^0-9+().\s-]", "", value)
            invalid = not 8 <= len(re.sub(r"\D", "", value)) <= 20
        elif value and field_type == "select":
            value = value.lower()
            options = {str(k).lower(): k for k in rule.get("options", {})}
            invalid = value not in options
            if not invalid:
                value = str(options[value])
        elif value and field_type == "number":
            invalid = not re.fullmatch(r"[0-9]+", value) or not rule.get(
                "min_value", 0
            ) <= int(value) <= rule.get("max_value", 2147483647)
        if invalid:
            errors.append({"field": key, "message": "Confira este campo."})
        clean[key] = value
    if errors:
        raise HTTPException(
            422, detail={"message": "Confira os campos informados.", "errors": errors}
        )
    return clean


def submit(db, kind, payload, request):
    if kind not in FORMS:
        raise HTTPException(404, "Formulário não encontrado.")
    check_origin(request)
    verify_challenge(payload.csrf, kind)
    result = {
        "status": "success",
        "message": "Solicitação recebida! Nossa equipe entrará em contato.",
    }
    if payload.company_website:
        return result
    request_id = str(payload.request_id)
    if db.scalar(select(Lead.id).where(Lead.request_id == request_id)):
        return result
    peer = fingerprint(request)
    rate_limit(db, f"lead:{kind}:{peer}")
    data = validate_fields(kind, payload.fields)
    lead = Lead(
        request_id=request_id,
        form_type=kind,
        data=data,
        consent=True,
        source=payload.source,
        fingerprint=peer,
    )
    db.add(lead)
    try:
        db.flush()
        db.add(
            Outbox(
                event_key=f"lead:{lead.id}",
                kind="lead_notification",
                payload={"lead_id": lead.id},
            )
        )
        db.commit()
    except IntegrityError:
        db.rollback()
        if not db.scalar(select(Lead.id).where(Lead.request_id == request_id)):
            raise
    return result
