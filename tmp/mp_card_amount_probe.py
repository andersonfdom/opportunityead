"""Sonda SANDBOX (TEST- apenas): replica o payload do backend e imprime o erro completo do MP."""

import json
import os
import httpx

creds = {}
for line in open(".env", encoding="utf-8"):
    line = line.strip()
    if line and not line.startswith("#") and "=" in line:
        k, v = line.split("=", 1)
        creds[k.strip()] = v.strip().strip("'\"")

token = creds["MERCADO_PAGO_ACCESS_TOKEN"]
public = creds["MERCADO_PAGO_PUBLIC_KEY"]
assert token.startswith("TEST-") and public.startswith("TEST-"), "somente TEST"

HEADERS = {"Authorization": "Bearer " + token}
out = {}
with httpx.Client(
    base_url="https://api.mercadopago.com", timeout=25, trust_env=False
) as c:
    methods = c.get("/v1/payment_methods", headers=HEADERS)
    out["sandbox_card_methods"] = [
        (m["id"], m["payment_type_id"], m["status"])
        for m in methods.json()
        if m.get("payment_type_id") == "credit_card"
    ]
    ct = c.post(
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
    )
    card = ct.json()
    out["card_token"] = {"http": ct.status_code, "id": card.get("id")}
    if not card.get("id"):
        out["card_token"]["body"] = card
    for amount in ("0.01", "0.50", "700.01"):
        body = {
            "transaction_amount": float(amount),
            "description": "Opportunity EAD — pedido sondagem",
            "external_reference": "probe-" + amount.replace(".", "-"),
            "metadata": {"opportunity_request_id": "probe"},
            "payer": {
                "email": "probe@example.com",
                "first_name": "APRO",
                "last_name": "APRO",
                "identification": {"type": "CPF", "number": "12345678909"},
            },
            "token": card.get("id", "fake"),
            "payment_method_id": (card.get("payment_method") or {}).get("id", "master"),
            "installments": 1,
        }
        r = c.post(
            "/v1/payments",
            headers={**HEADERS, "X-Idempotency-Key": "00000000-0000-4000-8000-" + str(abs(hash(amount)) % 10**12).rjust(12, "0")},
            json=body,
        )
        data = r.json() if "json" in r.headers.get("content-type", "") else {"text": r.text[:400]}
        out["amount_" + amount] = {
            "http": r.status_code,
            "payment_status": data.get("status"),
            "status_detail": data.get("status_detail"),
            "error": data.get("error"),
            "message": data.get("message"),
            "cause": data.get("cause"),
            "payment_id": data.get("id"),
        }
        if data.get("id") and data.get("live_mode") is False:
            c.put("/v1/payments/" + str(data["id"]), headers=HEADERS, json={"status": "cancelled"})
print(json.dumps(out, ensure_ascii=False, indent=2))
