"""Sonda SANDBOX (TEST-): descobre o valor mínimo aceito no cartão criando um token por tentativa."""

import json
import uuid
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
rows = []
with httpx.Client(
    base_url="https://api.mercadopago.com", timeout=25, trust_env=False
) as c:
    for amount in ("0.01", "0.05", "0.10", "0.20", "0.30", "0.40", "0.49", "0.50", "1.00"):
        card = c.post(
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
        ).json()
        key = str(uuid.uuid4())
        r = c.post(
            "/v1/payments",
            headers={**HEADERS, "X-Idempotency-Key": key},
            json={
                "transaction_amount": float(amount),
                "description": "Opportunity EAD - sondagem minimo cartao",
                "external_reference": "probe-min-" + amount.replace(".", "-"),
                "payer": {
                    "email": "probe@example.com",
                    "first_name": "APRO",
                    "last_name": "APRO",
                    "identification": {"type": "CPF", "number": "12345678909"},
                },
                "token": card.get("id"),
                "payment_method_id": "master",
                "installments": 1,
            },
        )
        d = r.json()
        rows.append(
            {
                "amount": amount,
                "http": r.status_code,
                "status": d.get("status"),
                "error": d.get("error"),
                "message": d.get("message"),
                "cause": (d.get("cause") or [{}])[0].get("code")
                if isinstance(d.get("cause"), list) and d.get("cause")
                else None,
                "cause_desc": (d.get("cause") or [{}])[0].get("description")
                if isinstance(d.get("cause"), list) and d.get("cause")
                else None,
            }
        )
        if d.get("id") and d.get("live_mode") is False:
            c.put("/v1/payments/" + str(d["id"]), headers=HEADERS, json={"status": "cancelled"})
print(json.dumps(rows, ensure_ascii=False, indent=2))
