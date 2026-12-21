"""Optional adapter for the originally inactive Akismet plugin."""

import ipaddress
import os
import httpx
from fastapi import HTTPException
from app.config import INTEGRATIONS_ENABLED, PUBLIC_URL


def check_comment(comment):
    key = os.getenv("AKISMET_API_KEY", "")
    if (
        not INTEGRATIONS_ENABLED
        or os.getenv("AKISMET_ENABLED", "false").lower() != "true"
        or not key
    ):
        raise HTTPException(503, "Antispam não configurado ou desabilitado.")
    address = comment.get("comment_author_IP", "")
    try:
        ipaddress.ip_address(address)
    except ValueError:
        raise HTTPException(
            422, "O comentário não preservou um IP válido para consulta ao antispam."
        )
    data = {
        "api_key": key,
        "blog": PUBLIC_URL,
        "user_ip": address,
        "user_agent": comment.get("comment_agent", ""),
        "comment_type": "comment",
        "comment_author": comment.get("comment_author", ""),
        "comment_author_email": comment.get("comment_author_email", ""),
        "comment_author_url": comment.get("comment_author_url", ""),
        "comment_content": comment.get("comment_content", ""),
        "blog_lang": "pt_br",
        "is_test": os.getenv("AKISMET_TEST_MODE", "true"),
    }
    try:
        with httpx.Client(timeout=15, follow_redirects=False) as client:
            result = client.post(
                "https://rest.akismet.com/1.1/comment-check", data=data
            )
            result.raise_for_status()
        if result.text.strip() not in {"true", "false"}:
            raise ValueError("Invalid provider response")
        return result.text.strip() == "true"
    except (httpx.HTTPError, ValueError):
        raise HTTPException(
            502, "Não foi possível verificar o comentário. A moderação foi preservada."
        )
