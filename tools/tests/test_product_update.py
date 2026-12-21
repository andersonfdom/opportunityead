"""Preço do catálogo e migração textual em SQLite, sem pedidos de teste reais."""

from decimal import Decimal
import json
from pathlib import Path
import sys

import pytest
from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "backend"))
from app.database import Base
from app.models import Cart, Course, Order, Page, Setting
from app.repositories.content import course_dict
from app.services.commerce import priced_items
from update_products import apply_changes, collect_changes, product_html, product_words


def test_visible_words_preserve_markup_resources_and_destinations():
    original = ('<a href="/cursos/" class="cursos">Cursos &amp; recursos</a>\n'
                '<p>Conhecer o curso. CURSOS, Curso, recursos e percurso.</p>'
                '<script>const rota="/cursos/";</script><style>.cursos { color:red }</style>')
    updated = product_html(original)
    assert updated == ('<a href="/cursos/" class="cursos">Produtos &amp; recursos</a>\n'
                       '<p>Conhecer o produto. PRODUTOS, Produto, recursos e percurso.</p>'
                       '<script>const rota="/cursos/";</script><style>.cursos { color:red }</style>')
    assert product_words("recursos, percurso e concursos") == "recursos, percurso e concursos"


def test_plan_prices_keep_period_and_other_business_amounts():
    html = ('<p class="plan-card__price">R$ 600/ano ou 12x de R$ 50</p>'
            '<p class="study-mode-card__price">R$ 1.200,00 ou em até 12x de R$ 100,00.</p>'
            '<p>Investimento da franquia: R$ 50.000,00</p>')
    assert product_html(html, plans=True) == (
        '<p class="plan-card__price">R$ 700,00 por ano</p>'
        '<p class="study-mode-card__price">R$ 700,00</p>'
        '<p>Investimento da franquia: R$ 50.000,00</p>'
    )


@pytest.fixture
def db():
    engine = create_engine("sqlite://")
    Base.metadata.create_all(engine)
    with Session(engine) as session:
        yield session
    engine.dispose()


def test_backup_catalog_cart_and_idempotency_without_repricing_orders(db, tmp_path):
    for index, price in enumerate((Decimal("200"), Decimal("700"), None), start=1):
        db.add(Course(id=index, slug=f"curso-{index}", title="Curso de exemplo",
                      status="draft" if index == 3 else "publish", price=price,
                      regular_price=Decimal("900"), description='<a href="/cursos/">Ver cursos</a>',
                      attributes={"course": {"name": "Curso", "value": "curso completo"}},
                      seo={"title": "Curso", "canonical": "/cursos/"}))
    db.add(Page(id=1, path="/cursos/", slug="cursos", title="Cursos", status="publish",
                layout='<h3>Cursos em destaque</h3>'))
    db.add(Setting(key="menu", public=True, value=[{"id": 1, "label": "Cursos", "url": "/cursos/"}]))
    db.add(Cart(id=1, token_hash="fixture", items=[]))
    db.flush()
    db.add(Order(id=1, request_id="fixture", cart_id=1, access_hash="fixture", billing={},
                 items=[{"title": "Curso comprado", "unit_price": "200.00"}], total=Decimal("200")))
    db.commit()
    changes = collect_changes(db)
    assert db.get(Course, 1).price == Decimal("200")  # dry-run não altera dados
    backup = apply_changes(db, changes, tmp_path)
    db.commit()
    records = json.loads((backup / "changes.json").read_text(encoding="utf-8"))
    assert any(row["before"].get("price") == "200.00" for row in records)
    assert all(row.price == row.regular_price == Decimal("700") for row in db.scalars(select(Course)))
    assert db.get(Course, 3).status == "draft"
    assert db.get(Course, 1).slug == "curso-1"
    assert db.get(Course, 1).seo == {"title": "Produto", "canonical": "/cursos/"}
    assert db.get(Page, 1).title == "Produtos" and db.get(Page, 1).path == "/cursos/"
    assert db.get(Order, 1).total == Decimal("200")
    assert db.get(Order, 1).items[0]["title"] == "Curso comprado"
    listed = course_dict(db.get(Course, 1), {})
    cart, total = priced_items(db, [{"course_id": 1, "quantity": 1}, {"course_id": 2, "quantity": 1}])
    assert listed["price"] == Decimal("700")
    assert all(Decimal(item["unit_price"]) == Decimal("700") for item in cart)
    assert total == Decimal("1400")
    assert collect_changes(db) == []


def test_failed_commit_can_roll_back_all_updates(db, tmp_path):
    db.add(Course(id=1, slug="fixture", title="Curso", status="publish", price=Decimal("420")))
    db.commit()
    apply_changes(db, collect_changes(db), tmp_path)
    db.rollback()
    assert db.get(Course, 1).price == Decimal("420")
    assert db.get(Course, 1).title == "Curso"
