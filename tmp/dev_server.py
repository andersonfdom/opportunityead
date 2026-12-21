"""Servidor local de dev com SQLite e dados mínimos para testar a UI."""
import os
import pathlib
import sys
import tempfile
from decimal import Decimal

sys.path.insert(0, r"D:\Projetos\opportunityead\backend")
from dotenv import dotenv_values

mp_vars = {
    k: v
    for k, v in dotenv_values(r"D:\Projetos\opportunityead\opportunityead.env").items()
    if k.startswith("MERCADO_PAGO_") and v
}
envfile = pathlib.Path(tempfile.mkdtemp()) / "dev.env"
envfile.write_text(
    "APP_SECRET=" + "a" * 48 + "\n"
    "DATABASE_URL=mysql+pymysql://u:p@127.0.0.1/testdb\n"
    "PUBLIC_URL=http://127.0.0.1:5173\n"
    + "".join(f"{k}={v}\n" for k, v in mp_vars.items()),
    encoding="utf-8",
)
os.environ["OPPORTUNITY_ENV_FILE"] = str(envfile)

from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker
from app import database

db_path = pathlib.Path(r"D:\Projetos\opportunityead\tmp\dev.sqlite3")
test_engine = create_engine(
    f"sqlite:///{db_path}", connect_args={"check_same_thread": False}
)
database.engine = test_engine
database.SessionLocal = sessionmaker(
    bind=test_engine, autoflush=False, expire_on_commit=False
)

import app.models as models

database.Base.metadata.create_all(test_engine)

from app.main import app

with database.SessionLocal() as db:
    if not db.scalar(select(models.Course)):
        db.add(models.Course(slug="curso-pago", title="Curso Pago Teste", status="publish", price=Decimal("50.00"), hours=40, excerpt="<p>Curso pago de teste.</p>"))
        db.add(models.Course(slug="curso-gratis", title="Curso Gratis Teste", status="publish", price=Decimal("0.00"), hours=20, excerpt="<p>Curso gratis de teste.</p>"))
        db.add(models.Page(path="/carrinho/", slug="carrinho", title="Carrinho", status="publish", template="cart"))
        db.add(models.Page(path="/finalizar-compra/", slug="finalizar-compra", title="Finalização da compra", status="publish", template="checkout"))
        db.add(models.Page(path="/cursos/", slug="cursos", title="Produtos", status="publish"))
        db.add(models.Page(path="/", slug="inicio", title="Início", status="publish", layout='<section class="course-catalog"></section>'))
        settings = {
            "name": "Opportunity EAD",
            "description": "Ambiente de teste",
            "menu": [
                {"id": 1, "parent": 0, "label": "Início", "url": "/"},
                {"id": 2, "parent": 0, "label": "Produtos", "url": "/cursos/"},
            ],
            "header_layout": '<header class="site-header"><div class="container"><a href="/">Opportunity EAD</a><nav><oe-navigation data-location="primary"></oe-navigation></nav></div></header>',
            "footer_layout": '<footer class="site-footer"><div class="site-footer__bottom"></div></footer>',
            "public_settings": {},
            "logo": "",
            "privacy_url": "/politica-de-privacidade/",
            "booking_url": "",
            "login_url": "/minha-conta/",
            "source_site": "",
        }
        for key, value in settings.items():
            db.add(models.Setting(key=key, value=value, public=True))
        db.commit()

import uvicorn

uvicorn.run(app, host="127.0.0.1", port=8000, log_level="warning")