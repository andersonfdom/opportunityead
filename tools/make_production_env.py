"""Gera o ambiente privado de produção a partir das credenciais MCP, sem imprimi-las."""

import json
import re
import sys
from pathlib import Path

BASE = Path("D:/Projetos/opportunityead/artifacts/private")
CRED = BASE / "mcp-production-credentials.json"
OUT = BASE / "opportunityead.production.env"

text = json.loads(CRED.read_text(encoding="utf-8"))["structuredContent"]["result"]
production = text.split("## Test")[0]


def grab(label):
    match = re.search(rf"\*\*{label}:\*\*\s*(\S+)", production)
    if not match:
        sys.exit(f"Campo ausente: {label}")
    return match.group(1)


access_token = grab("Access Token")
public_key = grab("Public Key")
assert access_token.startswith("APP_USR-"), "Access Token de produção inesperado"
assert public_key.startswith("APP_USR-"), "Public Key de produção inesperada"

content = f"""# Ambiente de PRODUÇÃO do Opportunity EAD (gerado em 2026-11-30).
# NUNCA enviar o .env local de teste para o servidor.
# No servidor (/domains/opportunityead.com/public_html/api/opportunityead.env),
# PRESERVE as linhas já existentes de DATABASE_URL, APP_SECRET, MEDIA_DIR e BACKUP_DIR;
# acrescente/substitua apenas as linhas MERCADO_PAGO_*, PUBLIC_URL, CORS_ORIGINS,
# COOKIE_SECURE e INTEGRATIONS_ENABLED abaixo.
# Este arquivo contém segredos reais: mantenha em artifacts/private (fora do FTP e do git).
PUBLIC_URL=https://opportunityead.com
CORS_ORIGINS=https://opportunityead.com
COOKIE_SECURE=true
INTEGRATIONS_ENABLED=true
MERCADO_PAGO_ENABLED=true
MERCADO_PAGO_SANDBOX=false
MERCADO_PAGO_ACCESS_TOKEN={access_token}
MERCADO_PAGO_PUBLIC_KEY={public_key}
# Falta apenas o segredo abaixo: copie a "Assinatura secreta" do painel
# (Integrações > Opportunit > Webhooks > Configurar notificações > Modo de produção)
# e cole após o sinal de igual. Não cole no chat.
MERCADO_PAGO_WEBHOOK_SECRET=
"""
OUT.write_text(content, encoding="utf-8")
print(
    json.dumps(
        {
            "arquivo": str(OUT),
            "access_token_definido": True,
            "public_key_definida": True,
            "webhook_secret_pendente": True,
        }
    )
)
