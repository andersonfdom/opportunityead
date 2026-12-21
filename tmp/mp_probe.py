"""Somente LEITURA: consulta a conta Mercado Pago de um arquivo .env para diagnosticar um pedido."""

import json
import os
import sys
import httpx

env_file = sys.argv[1]
external_reference = sys.argv[2] if len(sys.argv) > 2 else ""

creds = {}
for line in open(env_file, encoding="utf-8"):
    line = line.strip()
    if not line or line.startswith("#") or "=" not in line:
        continue
    k, v = line.split("=", 1)
    creds[k.strip()] = v.strip().strip("'\"")

token = creds.get("MERCADO_PAGO_ACCESS_TOKEN", "")
print("credential_prefix:", token[:7], "sandbox_flag:", creds.get("MERCADO_PAGO_SANDBOX"))

headers = {"Authorization": "Bearer " + token}
out = {}
with httpx.Client(base_url="https://api.mercadopago.com", timeout=25, trust_env=False) as c:
    r = c.get("/v1/users/me", headers=headers)
    d = r.json() if r.status_code < 400 else r.text
    out["users_me"] = {
        "http": r.status_code,
        "id": d.get("id") if isinstance(d, dict) else d,
        "site_id": d.get("site_id") if isinstance(d, dict) else None,
        "registration_date": d.get("registration_date") if isinstance(d, dict) else None,
    }
    r = c.get("/v1/payment_methods", headers=headers)
    if r.status_code < 400:
        out["payment_methods"] = [
            {
                "id": m.get("id"),
                "name": m.get("name"),
                "payment_type_id": m.get("payment_type_id"),
                "status": m.get("status"),
                "settings": m.get("settings"),
            }
            for m in r.json()
        ]
    else:
        out["payment_methods"] = {"http": r.status_code, "body": r.text[:500]}
    if external_reference:
        r = c.get(
            "/v1/payments/search",
            headers=headers,
            params={"external_reference": external_reference, "limit": 20},
        )
        if r.status_code < 400:
            data = r.json()
            out["search"] = {
                "http": r.status_code,
                "paging": data.get("paging"),
                "results": [
                    {
                        "id": p.get("id"),
                        "status": p.get("status"),
                        "status_detail": p.get("status_detail"),
                        "transaction_amount": p.get("transaction_amount"),
                        "payment_method_id": p.get("payment_method_id"),
                        "installments": p.get("installments"),
                        "live_mode": p.get("live_mode"),
                        "external_reference": p.get("external_reference"),
                        "reason": p.get("reason"),
                        "gateway_ref_id": p.get("gateway_ref_id"),
                    }
                    for p in data.get("results", [])
                ],
            }
        else:
            out["search"] = {"http": r.status_code, "body": r.text[:500]}
print(json.dumps(out, ensure_ascii=False, indent=2))
