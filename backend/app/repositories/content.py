import unicodedata
from sqlalchemy import select, func, or_
from app.models import Category, Course, CourseCategory, Page, Setting


def settings(db, public_only=True):
    query = select(Setting)
    if public_only:
        query = query.where(Setting.public.is_(True))
    return {row.key: row.value for row in db.scalars(query)}


def course_categories(db, ids):
    if not ids:
        return {}
    rows = db.execute(
        select(CourseCategory.course_id, Category)
        .join(Category)
        .where(CourseCategory.course_id.in_(ids))
    ).all()
    output = {}
    for course_id, category in rows:
        output.setdefault(course_id, []).append(
            {
                "id": category.id,
                "slug": category.slug,
                "name": category.name,
                "kind": category.kind,
            }
        )
    return output


def course_dict(course, categories):
    keys = [
        "id",
        "legacy_id",
        "slug",
        "title",
        "description",
        "excerpt",
        "hours",
        "price",
        "regular_price",
        "image",
        "image_alt",
        "attributes",
        "seo",
        "sku",
        "sold_individually",
    ]
    result = {key: getattr(course, key) for key in keys}
    result["categories"] = categories.get(course.id, [])
    # Preço abaixo de R$ 1,00 é tratado como teste/configuração pendente:
    # não vender em produção até a equipe confirmar o preço final.
    result["purchasable"] = course.price is not None and course.price >= 1
    result["path"] = "/produto/" + course.slug + "/"
    return result


def courses(
    db, search="", category="", page=1, limit=18, order="title", taxonomy="product_cat"
):
    query = select(Course).where(Course.status == "publish")
    if search:
        escaped = search.replace("\\", "\\\\").replace("%", r"\%").replace("_", r"\_")
        query = query.where(Course.title.ilike("%" + escaped + "%", escape="\\"))
    if category:
        def norm(value):
            return "".join(
                c for c in unicodedata.normalize("NFKD", value or "")
                if not unicodedata.combining(c)
            ).lower().replace(" ", "-")
        wanted = norm(category)
        matched = [
            row.id
            for row in db.scalars(select(Category).where(Category.kind == taxonomy))
            if norm(row.slug) == wanted or wanted in norm(row.name)
        ]
        query = query.where(
            Course.id.in_(
                select(CourseCategory.course_id).where(
                    CourseCategory.category_id.in_(matched or [-1])
                )
            )
        )
    total = db.scalar(select(func.count()).select_from(query.subquery()))
    sort = {
        "title": Course.title.asc(),
        "recent": Course.id.desc(),
        "price": Course.price.asc(),
        "price-desc": Course.price.desc(),
    }[order]
    rows = list(
        db.scalars(
            query.order_by(sort, Course.id).offset((page - 1) * limit).limit(limit)
        )
    )
    categories = course_categories(db, [r.id for r in rows])
    return {
        "items": [course_dict(r, categories) for r in rows],
        "total": total,
        "page": page,
        "limit": limit,
    }
