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
from urllib.parse import urlsplit
from wsgiref.util import setup_testing_defaults


def report_error():
    details = traceback.format_exc()
    for name, value in os.environ.items():
        if value and any(
            word in name.upper()
            for word in ("PASSWORD", "SECRET", "TOKEN", "DATABASE_URL", "API_KEY")
        ):
            details = details.replace(value, "[OCULTO]")
    details = re.sub(
        r"([a-z][a-z0-9+.-]*://)[^\s/@]+:[^\s@]+@", r"\1[OCULTO]@", details, flags=re.I
    )
    print(details, file=sys.stderr, flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--check-db",
        action="store_true",
        help="Testa SELECT 1 e as tabelas do projeto, sem alterar dados.",
    )
    parser.add_argument(
        "--check-content",
        action="store_true",
        help="Confere página inicial, catálogo e administrador ativo; implica --check-db.",
    )
    parser.add_argument(
        "--check-media",
        action="store_true",
        help="Testa escrita em MEDIA_DIR com um arquivo temporário removido ao final.",
    )
    parser.add_argument(
        "--production",
        action="store_true",
        help="Exige domínio público e cookies HTTPS de produção.",
    )
    options = parser.parse_args()
    root = Path(__file__).resolve().parent
    sys.path.insert(0, str(root))
    target_file = root / ".python-version"
    target = (
        target_file.read_text(encoding="utf-8").strip()
        if target_file.exists()
        else "3.13.17"
    )
    current = ".".join(map(str, sys.version_info[:3]))
    print("Python em uso: " + current, flush=True)
    print("Executável: " + sys.executable, flush=True)
    if sys.version_info[:2] != (3, 13):
        print("FALHA: selecione Python 3.13.x no painel.", flush=True)
        return 1
    if current != target:
        print(
            "INFO: validando Python " + current + "; referência local " + target + ".",
            flush=True,
        )
    env_found = (
        (root / "opportunityead.env").is_file()
        or (root / ".env").is_file()
        or bool(os.environ.get("OPPORTUNITY_ENV_FILE"))
    )
    print(
        "Arquivo de ambiente: "
        + ("encontrado" if env_found else "ausente; verifique as variáveis no painel"),
        flush=True,
    )

    failed = False
    for package, module in [
        ("fastapi", "fastapi"),
        ("uvicorn", "uvicorn"),
        ("a2wsgi", "a2wsgi"),
        ("SQLAlchemy", "sqlalchemy"),
        ("PyMySQL", "pymysql"),
        ("cryptography", "cryptography"),
        ("pydantic", "pydantic"),
        ("python-dotenv", "dotenv"),
        ("httpx", "httpx"),
        ("email-validator", "email_validator"),
        ("python-multipart", "multipart"),
        ("bleach", "bleach"),
        ("openpyxl", "openpyxl"),
    ]:
        try:
            importlib.import_module(module)
            print("OK: " + package + " " + version(package), flush=True)
        except Exception as exc:
            print(
                "FALHA: "
                + package
                + " ("
                + type(exc).__name__
                + "). Execute install.py com este mesmo Python.",
                flush=True,
            )
            failed = True
    if failed:
        return 1

    try:
        from passenger_wsgi import application
    except RecursionError:
        print(
            "FALHA: recursão no inicializador. No painel, selecione app_entry.py "
            "como arquivo de inicialização e application como ponto de entrada. "
            "Envie app_entry.py e passenger_wsgi.py do pacote corrigido e reinicie. "
            "passenger_wsgi.py não pode carregar a si mesmo.",
            flush=True,
        )
        return 1
    except Exception as exc:
        print(
            "FALHA ao iniciar passenger_wsgi.application: " + type(exc).__name__,
            flush=True,
        )
        report_error()
        print(
            "Consulte o traceback no stderr.log. Não envie senhas ou o conteúdo do .env.",
            flush=True,
        )
        return 1

    def request(path):
        environ = {}
        setup_testing_defaults(environ)
        url = urlsplit(path)
        environ.update(
            {
                "SCRIPT_NAME": "/api",
                "PATH_INFO": url.path,
                "QUERY_STRING": url.query,
                "wsgi.input": BytesIO(),
            }
        )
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
        from app.config import COOKIE_SECURE, CORS_ORIGINS, MEDIA_DIR, PUBLIC_URL

        if options.production:
            if (
                PUBLIC_URL != "https://opportunityead.com"
                or not COOKIE_SECURE
                or PUBLIC_URL not in CORS_ORIGINS
            ):
                raise RuntimeError(
                    "Produção exige PUBLIC_URL=https://opportunityead.com, COOKIE_SECURE=true e a origem em CORS_ORIGINS."
                )
            print("OK: domínio, CORS e cookies de produção.", flush=True)
            from app.services.commerce import payment_configured

            if not payment_configured():
                raise RuntimeError(
                    "Mercado Pago não está configurado para produção. "
                    "Revise MERCADO_PAGO_ENABLED, MERCADO_PAGO_SANDBOX e as credenciais."
                )
            print("OK: Mercado Pago configurado para produção.", flush=True)
        if options.check_media:
            from tempfile import TemporaryFile

            if not MEDIA_DIR.is_dir():
                raise RuntimeError(
                    "MEDIA_DIR deve apontar para a pasta media já publicada no frontend."
                )
            with TemporaryFile(dir=MEDIA_DIR) as probe:
                probe.write(b"opportunity-media-check")
            print("OK: MEDIA_DIR existe e permite escrita.", flush=True)
        request("/")
        docs = request("/docs")
        if b"/api/openapi.json" not in docs:
            raise RuntimeError("Endereço do schema incorreto")
        schema = json.loads(request("/openapi.json"))
        paths = schema.get("paths", {})
        for required in ("/api/health", "/api/site"):
            if required not in paths:
                raise RuntimeError("Rota ausente no schema: " + required)
        request("/robots.txt")
        if options.check_db or options.check_content:
            request("/health")
            from sqlalchemy import inspect
            from app import models  # noqa: F401  registra as tabelas no metadata
            from app.database import Base, engine

            inspector = inspect(engine)
            tables = set(inspector.get_table_names())
            missing = sorted(set(Base.metadata.tables) - tables)
            if missing:
                print(
                    "FALHA: tabelas ausentes ("
                    + str(len(missing))
                    + "). Execute scripts/upgrade_schema.py no ambiente da aplicação.",
                    flush=True,
                )
                print(
                    "Tabelas ausentes: "
                    + ", ".join(missing[:10])
                    + ("..." if len(missing) > 10 else ""),
                    flush=True,
                )
                return 1
            absent_columns = []
            for name, table in Base.metadata.tables.items():
                actual = {column["name"] for column in inspector.get_columns(name)}
                absent_columns.extend(
                    name + "." + column for column in set(table.columns.keys()) - actual
                )
            if absent_columns:
                print(
                    "FALHA: colunas ausentes: " + ", ".join(sorted(absent_columns)),
                    flush=True,
                )
                return 1
            print(
                "OK: "
                + str(len(Base.metadata.tables))
                + " tabelas do projeto e suas colunas encontradas.",
                flush=True,
            )
            request("/site")
            request("/courses?limit=1")
            request("/sitemap.xml")
        if options.check_content:
            from sqlalchemy import select, func
            from app.database import SessionLocal
            from app.models import Course, Page, User

            with SessionLocal() as db:
                ready = {
                    "página inicial publicada": db.scalar(
                        select(func.count())
                        .select_from(Page)
                        .where(Page.path == "/", Page.status == "publish")
                    ),
                    "cursos publicados": db.scalar(
                        select(func.count())
                        .select_from(Course)
                        .where(Course.status == "publish")
                    ),
                    "administrador ativo": db.scalar(
                        select(func.count())
                        .select_from(User)
                        .where(User.role == "admin", User.active.is_(True))
                    ),
                }
            for label, count in ready.items():
                print(
                    ("OK: " if count else "FALHA: ") + label + " (" + str(count) + ")",
                    flush=True,
                )
            if not all(ready.values()):
                return 1
    except Exception as exc:
        print(
            "FALHA na verificação: " + type(exc).__name__ + ". Consulte stderr.log.",
            flush=True,
        )
        report_error()
        return 1
    print("OK: backend inicia e responde através da entrada WSGI em /api.", flush=True)
    print(
        "Esta verificação é interna. Valide também HTTPS, cookies e rotas pela URL pública após reiniciar no painel.",
        flush=True,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
