import os
from pathlib import Path
from dotenv import load_dotenv

APP_DIR = Path(__file__).resolve().parents[1]
ROOT = APP_DIR.parent
# CLI scripts and Passenger must load the same file, regardless of the folder
# name chosen in DirectAdmin. Explicit paths must never silently fall back.
if os.getenv("OPPORTUNITY_ENV_FILE"):
    ENV_FILE = Path(os.environ["OPPORTUNITY_ENV_FILE"]).expanduser()
    if not ENV_FILE.is_absolute():
        ENV_FILE = APP_DIR / ENV_FILE
    if not ENV_FILE.is_file():
        raise RuntimeError("OPPORTUNITY_ENV_FILE não aponta para um arquivo existente.")
else:
    ENV_FILE = next(
        (
            p
            for p in (APP_DIR / "opportunityead.env", APP_DIR / ".env", ROOT / ".env")
            if p.is_file()
        ),
        APP_DIR / "opportunityead.env",
    )
load_dotenv(ENV_FILE)
DATABASE_URL = os.getenv("DATABASE_URL", "")
APP_SECRET = os.getenv("APP_SECRET", "")
PUBLIC_URL = os.getenv("PUBLIC_URL", "http://localhost:5173").rstrip("/")
CORS_ORIGINS = [
    s.strip()
    for s in os.getenv(
        "CORS_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173"
    ).split(",")
    if s.strip()
]
COOKIE_SECURE = os.getenv("COOKIE_SECURE", "false").lower() == "true"
MEDIA_DIR = Path(
    os.getenv("MEDIA_DIR", str(ROOT / "frontend/public/media"))
).expanduser()
if not MEDIA_DIR.is_absolute():
    MEDIA_DIR = APP_DIR / MEDIA_DIR
BACKUP_DIR = Path(
    os.getenv("BACKUP_DIR", str(ROOT / "artifacts/private/backups"))
).expanduser()
if not BACKUP_DIR.is_absolute():
    BACKUP_DIR = APP_DIR / BACKUP_DIR
INTEGRATIONS_ENABLED = os.getenv("INTEGRATIONS_ENABLED", "false").lower() == "true"
# Dados públicos da empresa informados pelo cliente; .env pode sobrescrever
COMPANY_LEGAL_NAME = os.getenv("COMPANY_LEGAL_NAME", "DPR SERVICOS EMPRESARIAIS LTDA").strip()
COMPANY_TRADE_NAME = os.getenv("COMPANY_TRADE_NAME", "OPPORTUNITY PROFISSIONALIZANTE EAD").strip()
COMPANY_CNPJ = os.getenv("COMPANY_CNPJ", "50.964.835/0001-30").strip()
COMPANY_ADDRESS = os.getenv("COMPANY_ADDRESS", "Rua Leonardo de Fassio, 97, Jardim Santa Helena, São Paulo/SP, CEP 04.785-020").strip()
COMPANY_PHONE = os.getenv("COMPANY_PHONE", "(11) 93876-9218").strip()
COMPANY_EMAIL = os.getenv("COMPANY_EMAIL", "contato@opportunityead.com").strip() or "contato@opportunityead.com"
CERTIFICATE_ISSUER = os.getenv("CERTIFICATE_ISSUER", "").strip()


def validate_config():
    if not DATABASE_URL.startswith("mysql+pymysql://"):
        raise RuntimeError("Configure DATABASE_URL com MySQL/PyMySQL.")
    if len(APP_SECRET) < 32:
        raise RuntimeError("Configure APP_SECRET com pelo menos 32 caracteres.")
    if "*" in CORS_ORIGINS:
        raise RuntimeError("Configure origens CORS explícitas.")
