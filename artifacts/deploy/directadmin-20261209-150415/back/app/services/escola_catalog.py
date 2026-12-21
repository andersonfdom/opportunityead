from decimal import Decimal, InvalidOperation
from pathlib import Path
from urllib.parse import urlparse
import os, re, unicodedata
import httpx
from sqlalchemy import delete, select
from app.config import MEDIA_DIR
from app.models import Course, Category, CourseCategory, Cart, Order
from app.integrations.escola import call, IntegrationUnavailable, IntegrationUncertain
from app.services.html import clean_html


SCHEDULE_MARKER = "<br><br><b>Cronograma:</b><br>"


def price(value):
    value = str(value).strip()
    if not re.fullmatch(r"\d[\d.]*,\d{2}|\d+", value):
        raise IntegrationUncertain("Invalid provider price")
    try:
        return Decimal(value.replace(".", "").replace(",", "."))
    except InvalidOperation:
        raise IntegrationUncertain("Invalid provider price") from None


def cover(url, sku):
    parsed = urlparse(url)
    base = urlparse(os.getenv("ESCOLA_API_URL", "")).hostname
    allowed = {
        base,
        *[
            v.strip()
            for v in os.getenv("ESCOLA_MEDIA_HOSTS", "").split(",")
            if v.strip()
        ],
    }
    if (
        parsed.scheme != "https"
        or parsed.hostname not in allowed
        or parsed.username
        or parsed.password
        or parsed.port not in (None, 443)
    ):
        raise IntegrationUnavailable("Configure allowed cover hosts")
    with httpx.stream(
        "GET", url, timeout=20, follow_redirects=False, trust_env=False
    ) as response:
        response.raise_for_status()
        data = bytearray()
        for chunk in response.iter_bytes():
            data.extend(chunk)
            if len(data) > 10 * 1024 * 1024:
                raise IntegrationUncertain("Cover too large")
    if data.startswith(b"\xff\xd8\xff"):
        ext = ".jpg"
    elif data.startswith(b"\x89PNG\r\n\x1a\n"):
        ext = ".png"
    elif data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        ext = ".webp"
    else:
        raise IntegrationUncertain("Invalid cover")
    target = MEDIA_DIR / "escola" / (sku + ext)
    target.parent.mkdir(parents=True, exist_ok=True)
    if target.exists() and target.read_bytes() != data:
        raise IntegrationUncertain("Existing cover differs")
    if not target.exists():
        with target.open("xb") as out:
            out.write(data)
    return "/media/escola/" + target.name


def prepare(records):
    if not isinstance(records, list):
        raise IntegrationUncertain("Invalid course list")
    prepared = []
    identifiers = set()
    for item in records:
        if not isinstance(item, dict):
            raise IntegrationUncertain("Invalid course")
        identifier = Path(urlparse(str(item.get("capa_image", ""))).path).stem
        if not identifier.isdigit() or identifier in identifiers:
            raise IntegrationUncertain("Course identifier not confirmed")
        identifiers.add(identifier)
        title = str(item.get("nome", "")).strip()
        if not title or len(title) > 255:
            raise IntegrationUncertain("Invalid title")
        regular = price(item.get("preco", ""))
        sale = str(item.get("preco_promocional") or "").strip()
        actual = price(sale) if sale and sale != "0" else regular
        hours = str(item.get("carga_horaria", "")).strip()
        image_url = str(item.get("capa_image", "")).strip()
        parsed = urlparse(image_url)
        if parsed.scheme != "https" or not parsed.hostname:
            raise IntegrationUncertain("Invalid cover URL")
        prepared.append(
            {
                "identifier": identifier,
                "sku": identifier + "ea",
                "title": title,
                "status": (
                    "publish"
                    if str(item.get("status", "")).strip().upper() == "ATIVO"
                    else "draft"
                ),
                "price": actual,
                "regular_price": regular,
                "excerpt": clean_html(str(item.get("obs") or "")),
                "hours": int(hours) if hours.isdigit() else None,
                "image_url": image_url,
                "attributes": {
                    "carga-horaria": {
                        "name": "Carga Horária:",
                        "value": str(item.get("carga_horaria", "")) + " hora(s)",
                    },
                    "quantidade-de-aulas": {
                        "name": "Quantidade de aulas:",
                        "value": str(item.get("aulas", "")) + " aula(s)",
                    },
                    "escola_capa_url": image_url,
                },
            }
        )
    return prepared


def values_for(item, row):
    attributes = dict(row.attributes or {}) if row else {}
    attributes.update(item["attributes"])
    description = item["excerpt"]
    if row and SCHEDULE_MARKER in row.description:
        schedule = row.description.split(SCHEDULE_MARKER, 1)[1]
        if schedule:
            description += SCHEDULE_MARKER + schedule
    return {
        "source_key": "escola:" + item["identifier"],
        "title": item["title"],
        "status": item["status"],
        "description": description,
        "excerpt": item["excerpt"],
        "price": item["price"],
        "regular_price": item["regular_price"],
        "hours": item["hours"],
        "attributes": attributes,
    }


def plan(db, records, replace=False):
    prepared = prepare(records)
    external = {item["sku"] for item in prepared}
    existing = {
        row.sku: row for row in db.scalars(select(Course)) if row.sku in external
    }
    created = [item for item in prepared if item["sku"] not in existing]
    updated = []
    preserved = []
    for item in prepared:
        row = existing.get(item["sku"])
        if not row:
            continue
        values = values_for(item, row)
        if all(getattr(row, key) == value for key, value in values.items()):
            preserved.append(item)
        else:
            updated.append(item)
    removed = (
        [row for row in db.scalars(select(Course)) if row.sku not in external]
        if replace
        else []
    )
    if removed:
        removed_ids = {row.id for row in removed}
        for order in db.scalars(select(Order)):
            if any(
                item.get("course_id") in removed_ids
                for item in order.items
                if isinstance(item, dict)
            ):
                raise IntegrationUncertain(
                    "Cannot remove a course referenced by an order"
                )
    return {
        "prepared": prepared,
        "existing": existing,
        "created": created,
        "updated": updated,
        "preserved": preserved,
        "removed": removed,
    }


def image_for(item, row):
    if row and (row.attributes or {}).get("escola_capa_url") == item["image_url"]:
        name = Path(row.image).name
        target = MEDIA_DIR / "escola" / name
        if row.image.startswith("/media/escola/") and target.is_file():
            return row.image
    return cover(item["image_url"], item["sku"])


def sync(db, records=None, replace=False):
    records = call("cursos/listar", {}) if records is None else records
    result = plan(db, records, replace=replace)
    category = db.scalar(
        select(Category).where(
            Category.slug == "uncategorized", Category.kind == "product_cat"
        )
    )
    for item in result["created"]:
        slug = (
            re.sub(
                r"[^a-z0-9]+",
                "-",
                unicodedata.normalize("NFKD", item["title"])
                .encode("ascii", "ignore")
                .decode()
                .lower(),
            ).strip("-")
            or "produto-" + item["identifier"]
        )
        if db.scalar(select(Course.id).where(Course.slug == slug)):
            slug += "-" + item["identifier"]
        row = Course(
            slug=slug,
            sku=item["sku"],
            image=image_for(item, None),
            image_alt="",
            virtual=True,
            sold_individually=False,
            **values_for(item, None),
        )
        db.add(row)
        db.flush()
        if category:
            db.add(CourseCategory(course_id=row.id, category_id=category.id))
    for item in result["updated"]:
        row = result["existing"][item["sku"]]
        for key, value in values_for(item, row).items():
            setattr(row, key, value)
        row.image = image_for(item, row)
    if result["removed"]:
        removed_ids = [row.id for row in result["removed"]]
        db.execute(
            delete(CourseCategory).where(CourseCategory.course_id.in_(removed_ids))
        )
        for cart in db.scalars(select(Cart)):
            items = [
                item
                for item in cart.items
                if not isinstance(item, dict)
                or item.get("course_id") not in removed_ids
            ]
            if len(items) != len(cart.items):
                cart.items = items
        db.execute(delete(Course).where(Course.id.in_(removed_ids)))
        db.flush()
    return {
        "created": len(result["created"]),
        "updated": len(result["updated"]),
        "preserved": len(result["preserved"]),
        "removed": len(result["removed"]),
        "inactive": sum(item["status"] == "draft" for item in result["prepared"]),
    }
