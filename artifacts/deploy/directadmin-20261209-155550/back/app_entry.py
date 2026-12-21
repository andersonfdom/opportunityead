"""Entrada WSGI da aplicação; selecione app_entry.py no Python Selector.

Este arquivo fica separado de passenger_wsgi.py, que o painel pode regenerar.
"""

import os
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE_DIR))

if not os.environ.get("OPPORTUNITY_ENV_FILE"):
    for candidate in (BASE_DIR / "opportunityead.env", BASE_DIR / ".env"):
        if candidate.is_file():
            os.environ["OPPORTUNITY_ENV_FILE"] = str(candidate)
            break

from a2wsgi import ASGIMiddleware
from app.main import app

_wsgi_app = ASGIMiddleware(app)


def application(environ, start_response):
    """Mantém /api uma única vez quando o Passenger monta a aplicação nessa URL."""
    if environ.get("SCRIPT_NAME", "").rstrip("/") == "/api":
        environ = environ.copy()
        path = environ.get("PATH_INFO", "") or "/"
        if path != "/api" and not path.startswith("/api/"):
            path = "/api/" + path.lstrip("/")
        environ["SCRIPT_NAME"] = ""
        environ["PATH_INFO"] = path
    return _wsgi_app(environ, start_response)
