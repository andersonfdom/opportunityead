"""Diagnóstico local da aplicação no Python escolhido pela hospedagem.

Execute: python check_deploy.py [--check-db]
Não exibe credenciais nem cria ou altera tabelas.
"""
import argparse
import importlib
import json
import os
import re
import sys
import traceback
from importlib.metadata import version
from io import BytesIO
from pathlib import Path
from wsgiref.util import setup_testing_defaults


def report_error():
    details = traceback.format_exc()
    for name, value in os.environ.items():
        if value and any(word in name.upper() for word in ("PASSWORD", "SECRET", "TOKEN", "DATABASE_URL", "API_KEY")):
            details = details.replace(value, "[OCULTO]")
    details = re.sub(r"([a-z][a-z0-9+.-]*://)[^\s/@]+:[^\s@]+@", r"\1[OCULTO]@", details, flags=re.I)
    print(details, file=sys.stderr, flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check-db", action="store_true", help="Testa SELECT 1 e as tabelas do projeto, sem alterar dados.")
    options = parser.parse_args()
    root = Path(__file__).resolve().parent
    sys.path.insert(0, str(root))
    target_file = root / ".python-version"
    target = target_file.read_text(encoding="utf-8").strip() if target_file.exists() else "3.13.17"
    current = ".".join(map(str, sys.version_info[:3]))
    print("Python em uso: " + current, flush=True)
    print("Executável: " + sys.executable, flush=True)
    if current != target:
        print("AVISO: a versão alvo é " + target + ". Selecione esse Python no painel da hospedagem.", flush=True)
    env_found = (root / "opportunityead.env").is_file() or (root / ".env").is_file() or bool(os.environ.get("OPPORTUNITY_ENV_FILE"))
    print("Arquivo de ambiente: " + ("encontrado" if env_found else "ausente; verifique as variáveis no painel"), flush=True)

    failed = False
    for package, module in [
        ("fastapi", "fastapi"), ("uvicorn", "uvicorn"), ("a2wsgi", "a2wsgi"),
        ("SQLAlchemy", "sqlalchemy"), ("PyMySQL", "pymysql"),
        ("cryptography", "cryptography"), ("pydantic", "pydantic"),
        ("python-dotenv", "dotenv"), ("httpx", "httpx"),
        ("email-validator", "email_validator"), ("python-multipart", "multipart"),
        ("bleach", "bleach"), ("openpyxl", "openpyxl"),
    ]:
        try:
            importlib.import_module(module)
            print("OK: " + package + " " + version(package), flush=True)
        except Exception as exc:
            print("FALHA: " + package + " (" + type(exc).__name__ + "). Execute install.py com este mesmo Python.", flush=True)
            failed = True
    if failed:
        return 1

    try:
        from passenger_wsgi import application
    except Exception as exc:
        print("FALHA ao iniciar passenger_wsgi.application: " + type(exc).__name__ + " - " + str(exc), flush=True)
        report_error()
        print("Consulte o traceback no stderr.log. Não envie senhas ou o conteúdo do .env.", flush=True)
        return 1

    def request(path):
        environ = {}
        setup_testing_defaults(environ)
        environ.update({"SCRIPT_NAME": "/api", "PATH_INFO": path, "wsgi.input": BytesIO()})
        response = {}

        def start_response(status, headers, exc_info=None):
            response["status"] = status

        chunks = application(environ, start_response)
        try:
            body = b"".join(chunks)
        finally:
            if hasattr(chunks, "close"):
                chunks.close()
        print("/api" + path + ": " + response["status"], flush=True)
        if not response["status"].startswith("200 "):
            raise RuntimeError("Falha na rota de diagnóstico")
        return body

    try:
        docs = request("/docs")
        if b"/api/openapi.json" not in docs:
            raise RuntimeError("Endereço do schema incorreto")
        schema = json.loads(request("/openapi.json"))
        paths = schema.get("paths", {})
        for required in ("/api/health", "/api/site"):
            if required not in paths:
                raise RuntimeError("Rota ausente no schema: " + required)
        if options.check_db:
            request("/health")
            request("/site")
            from sqlalchemy import inspect
            from app import models  # noqa: F401  registra as tabelas no metadata
            from app.database import Base, engine
            tables = set(inspect(engine).get_table_names())
            missing = sorted(set(Base.metadata.tables) - tables)
            if missing:
                print("FALHA: tabelas ausentes (" + str(len(missing)) + "). Execute scripts/upgrade_schema.py no ambiente da aplicação.", flush=True)
                print("Tabelas ausentes: " + ", ".join(missing[:10]) + ("..." if len(missing) > 10 else ""), flush=True)
                return 1
            print("OK: " + str(len(tables)) + " tabelas do projeto encontradas.", flush=True)
    except Exception as exc:
        print("FALHA na verificação: " + type(exc).__name__ + ". Consulte stderr.log.", flush=True)
        report_error()
        return 1
    print("OK: backend inicia e responde através da entrada WSGI em /api.", flush=True)
    print("Se a URL pública ainda falhar, confira a raiz, o Python e as permissões no painel/Apache.", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
