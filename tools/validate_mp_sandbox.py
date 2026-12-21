"""Provider sandbox probe with official test-card data; no application orders or live credentials."""

import json
import os
from datetime import datetime, timezone
from uuid import uuid4
import httpx
from app.config import ROOT

token = os.getenv("MERCADO_PAGO_ACCESS_TOKEN", "")
public = os.getenv("MERCADO_PAGO_PUBLIC_KEY", "")
if not token.startswith("TEST-") or not public.startswith("TEST-"):
    raise RuntimeError("Explicit TEST credentials required")
run = uuid4().hex
folder = ROOT / "artifacts/private/mp-sandbox" / run
folder.mkdir(parents=True)
report = {
    "sandbox_only": True,
    "application_orders_created": 0,
    "webhook_tested": False,
    "steps": [],
}


def record(name, response):
    data = response.json()
    (folder / (name + ".json")).write_text(
        json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    summary = {"step": name, "http_status": response.status_code}
    for key in ("status", "status_detail", "live_mode", "error"):
        if isinstance(data.get(key), (str, bool, int)):
            summary[key] = data[key]
    report["steps"].append(summary)
    return data


with httpx.Client(
    base_url="https://api.mercadopago.com",
    timeout=25,
    follow_redirects=False,
    trust_env=False,
) as client:
    card = record(
        "card_token",
        client.post(
            "/v1/card_tokens",
            params={"public_key": public},
            json={
                "card_number": "5480832801033311",
                "expiration_month": 11,
                "expiration_year": 2030,
                "security_code": "123",
                "cardholder": {
                    "name": "APRO",
                    "identification": {"type": "CPF", "number": "12345678909"},
                },
            },
        ),
    )
    base = {
        "transaction_amount": 10.0,
        "description": "Opportunity EAD - validacao sandbox",
        "external_reference": "opportunity-sandbox-" + run,
        "metadata": {"migration_sandbox": run},
        "payer": {
            "email": "opportunity-sandbox@example.com",
            "first_name": "APRO",
            "last_name": "APRO",
            "identification": {"type": "CPF", "number": "12345678909"},
        },
    }
    headers = {"Authorization": "Bearer " + token, "X-Idempotency-Key": run + "-card"}
    if card.get("id"):
        payment = record(
            "card_payment",
            client.post(
                "/v1/payments",
                headers=headers,
                json={
                    **base,
                    "token": card["id"],
                    "installments": 1,
                    "payment_method_id": "master",
                },
            ),
        )
        if payment.get("id") and payment.get("live_mode") is False:
            record(
                "card_lookup",
                client.get("/v1/payments/" + str(payment["id"]), headers=headers),
            )
            if payment.get("status") == "approved":
                record(
                    "card_refund",
                    client.post(
                        "/v1/payments/" + str(payment["id"]) + "/refunds",
                        headers={**headers, "X-Idempotency-Key": run + "-refund"},
                        json={},
                    ),
                )
    pix = record(
        "pix_payment",
        client.post(
            "/v1/payments",
            headers={**headers, "X-Idempotency-Key": run + "-pix"},
            json={
                **base,
                "external_reference": base["external_reference"] + "-pix",
                "payment_method_id": "pix",
            },
        ),
    )
    if (
        pix.get("id")
        and pix.get("live_mode") is False
        and pix.get("status") in {"pending", "in_process"}
    ):
        record(
            "pix_cancel",
            client.put(
                "/v1/payments/" + str(pix["id"]),
                headers=headers,
                json={"status": "cancelled"},
            ),
        )
report["verified_at"] = datetime.now(timezone.utc).isoformat()
(ROOT / "docs/audit/mercadopago-sandbox-validation.json").write_text(
    json.dumps(report, indent=2), encoding="utf-8"
)
print(json.dumps(report))
