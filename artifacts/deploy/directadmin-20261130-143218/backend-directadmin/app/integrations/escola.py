"""Contract recovered from the original Escola Avançada plugin; sandbox required."""

import os
from urllib.parse import urlparse
import httpx
from app.config import INTEGRATIONS_ENABLED


class IntegrationUnavailable(Exception):
    pass


class IntegrationUncertain(Exception):
    pass


def call(endpoint, data):
    if not INTEGRATIONS_ENABLED:
        raise IntegrationUnavailable("Integrations disabled")
    base = os.getenv("ESCOLA_API_URL", "").rstrip("/")
    token = os.getenv("ESCOLA_API_TOKEN", "")
    parsed = urlparse(base)
    if (
        not token
        or parsed.scheme != "https"
        or not parsed.hostname
        or parsed.username
        or parsed.password
        or parsed.port not in (None, 443)
        or parsed.query
        or parsed.fragment
    ):
        raise IntegrationUnavailable("Escola configuration missing")
    try:
        with httpx.Client(
            timeout=20, follow_redirects=False, trust_env=False
        ) as client:
            response = client.post(
                base + "/api/v2/index.php?" + endpoint,
                data={
                    **{k: v for k, v in data.items() if v is not None},
                    "token": token,
                },
            )
            response.raise_for_status()
            payload = response.json()
            if (
                not isinstance(payload, dict)
                or "resultado" not in payload
                or payload.get("erro")
            ):
                raise IntegrationUncertain("Unexpected provider contract")
            return payload["resultado"]
    except (httpx.HTTPError, ValueError):
        # The provider contract exposes no idempotency key. Do not retry mutations blindly.
        raise IntegrationUncertain("Provider response not confirmed") from None
