"""Atualiza textos do catálogo e preços para R$ 700; simula sem --apply."""

import argparse
from collections import Counter
from datetime import datetime
from decimal import Decimal
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))

from sqlalchemy import select
from app.config import BACKUP_DIR
from app.database import SessionLocal
from app.models import Category, Course, Page, Setting

PRICE = Decimal("700.00")
WORDS = re.compile(r"\bcursos?\b", re.IGNORECASE)
PLAN_PRICE = re.compile(
    r'(<p\b[^>]*\bclass=["\'][^"\']*\b(?:plan-card__price|study-mode-card__price)'
    r'\b[^"\']*["\'][^>]*>)(.*?)(</p\s*>)', re.IGNORECASE | re.DOTALL
)


def product_words(value):
    def replace(match):
        old = match.group()
        new = "produtos" if old.lower() == "cursos" else "produto"
        return new.upper() if old.isupper() else new.capitalize() if old[0].isupper() else new
    return WORDS.sub(replace, value)


class TextEdits(HTMLParser):
    """Localiza somente texto visível; preserva tags, atributos, URLs e scripts."""

    def __init__(self, source):
        super().__init__(convert_charrefs=False)
        self.lines = [0] + [match.end() for match in re.finditer("\n", source)]
        self.edits = []
        self.ignored = 0

    def handle_starttag(self, tag, attrs):
        if tag in {"script", "style"}:
            self.ignored += 1

    def handle_endtag(self, tag):
        if tag in {"script", "style"} and self.ignored:
            self.ignored -= 1

    def handle_data(self, data):
        if self.ignored:
            return
        replacement = product_words(data)
        if replacement != data:
            line, column = self.getpos()
            start = self.lines[line - 1] + column
            self.edits.append((start, start + len(data), replacement))


def product_html(value, plans=False):
    parser = TextEdits(value)
    parser.feed(value)
    parser.close()
    for start, end, replacement in reversed(parser.edits):
        value = value[:start] + replacement + value[end:]
    if plans:
        def price(match):
            annual = bool(re.search(r"/ano|por ano", match[2], re.IGNORECASE))
            return match[1] + "R$ 700,00" + (" por ano" if annual else "") + match[3]
        value = PLAN_PRICE.sub(price, value)
    return value


def named_text(value):
    """Altera rótulos/metadados, sem tocar em chaves ou endereços técnicos."""
    fields = {"title", "description", "name", "value", "label", "image_alt",
              "og_title", "og_description", "twitter_title", "twitter_description"}
    if isinstance(value, dict):
        return {
            key: product_html(item) if key in fields and isinstance(item, str)
            else named_text(item) if isinstance(item, (dict, list)) else item
            for key, item in value.items()
        }
    if isinstance(value, list):
        return [named_text(item) for item in value]
    return value


def collect_changes(db, lock=False):
    changes = []
    for model in (Course, Page, Category, Setting):
        query = select(model)
        if model is Setting:
            query = query.where(Setting.public.is_(True))
        if lock:
            query = query.with_for_update()
        for row in db.scalars(query):
            after = {}
            if model is Course:
                after = {"price": PRICE, "regular_price": PRICE}
                for field in ("title", "image_alt"):
                    after[field] = product_words(getattr(row, field))
                for field in ("description", "excerpt"):
                    after[field] = product_html(getattr(row, field))
                for field in ("attributes", "seo"):
                    after[field] = named_text(getattr(row, field))
            elif model is Page:
                after = {"title": product_words(row.title), "seo": named_text(row.seo)}
                for field in ("content", "layout"):
                    after[field] = product_html(getattr(row, field), plans=True)
            elif model is Category:
                after = {"name": product_words(row.name), "description": product_html(row.description)}
            elif row.key in {"header_layout", "footer_layout"}:
                after = {"value": product_html(row.value)}
            elif row.key in {"name", "description"}:
                after = {"value": product_words(row.value)}
            elif row.key == "menu":
                after = {"value": [{**item, "label": product_words(item["label"])} for item in row.value]}
            after = {field: value for field, value in after.items() if value != getattr(row, field)}
            if after:
                before = {field: getattr(row, field) for field in after}
                changes.append((row, before, after))
    return changes


def apply_changes(db, changes, backup_dir):
    if not changes:
        return None
    folder = Path(backup_dir) / (datetime.now().strftime("%Y%m%d-%H%M%S-%f") + "-products-700")
    folder.mkdir(parents=True, exist_ok=False)
    records = []
    for row, before, after in changes:
        key = "key" if isinstance(row, Setting) else "id"
        records.append({"table": row.__tablename__, "key": {key: getattr(row, key)},
                        "before": before, "after": after})
    # Os valores anteriores ficam gravados antes da primeira alteração no banco.
    (folder / "changes.json").write_text(
        json.dumps(records, ensure_ascii=False, indent=2, default=str), encoding="utf-8"
    )
    for row, before, after in changes:
        for field, value in after.items():
            setattr(row, field, value)
    db.flush()
    return folder


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--apply", action="store_true", help="Gravar após salvar os valores anteriores.")
    args = parser.parse_args()
    with SessionLocal() as db:
        changes = collect_changes(db, lock=args.apply)
        counts = Counter(type(row).__name__ for row, _, _ in changes)
        print(json.dumps({"modo": "aplicar" if args.apply else "simular", "registros": dict(counts),
                          "preco_unitario": str(PRICE)}, ensure_ascii=True))
        if args.apply:
            folder = apply_changes(db, changes, BACKUP_DIR)
            db.commit()
            print("Atualização concluída." if folder else "Tudo já está atualizado.")
            if folder:
                print("Backup dos valores anteriores:", folder)
        else:
            db.rollback()
            print("Nenhuma alteração gravada. Use --apply para aplicar.")


if __name__ == "__main__":
    main()
