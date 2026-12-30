from fastapi import APIRouter, Depends, HTTPException, Query, Request
from sqlalchemy import select, func, or_
from app.config import CERTIFICATE_ISSUER, COMPANY_ADDRESS, COMPANY_CNPJ, COMPANY_EMAIL, COMPANY_LEGAL_NAME, COMPANY_PHONE, COMPANY_TRADE_NAME
from app.database import get_db
from app.models import (
    Category,
    Page,
    Course,
    CourseCategory,
    PageCategory,
    Master,
    Testimonial,
)
from app.repositories import content
from app.schemas import LeadSubmission
from app.services.leads import FORMS, submit
from app.services.security import challenge

router = APIRouter(prefix="/api", tags=["Conteúdo público"])


@router.get("/archives/{kind}/{slug}")
def archive(
    kind: str, slug: str, page: int = Query(1, ge=1, le=10000), db=Depends(get_db)
):
    term = db.scalar(
        select(Category).where(Category.kind == kind, Category.slug == slug)
    )
    if kind not in {"category", "post_tag"} or not term:
        raise HTTPException(404, "Arquivo não encontrado.")
    statement = (
        select(Page)
        .join(PageCategory)
        .where(
            PageCategory.category_id == term.id,
            Page.status == "publish",
            Page.kind == "post",
        )
    )
    total = db.scalar(select(func.count()).select_from(statement.subquery()))
    rows = list(
        db.scalars(statement.order_by(Page.id.desc()).offset((page - 1) * 10).limit(10))
    )
    if page > 1 and not rows:
        raise HTTPException(404, "Arquivo não encontrado.")
    return {
        "title": term.name,
        "total": total,
        "page": page,
        "limit": 10,
        "items": [
            {
                "id": r.id,
                "title": r.title,
                "path": r.path,
                "content": r.content,
                "published_at": r.seo.get("published_at", ""),
            }
            for r in rows
        ],
    }


@router.get("/search")
def search(
    q: str = Query("", max_length=120),
    page: int = Query(1, ge=1, le=10000),
    db=Depends(get_db),
):
    query = q.replace("\\", "\\\\").replace("%", r"\%").replace("_", r"\_")
    items = []
    for model in [Page, Course]:
        statement = select(model).where(model.status == "publish")
        if query:
            body = model.content if model is Page else model.description
            statement = statement.where(
                or_(
                    model.title.ilike("%" + query + "%", escape="\\"),
                    body.ilike("%" + query + "%", escape="\\"),
                )
            )
        for r in db.scalars(statement):
            items.append(
                {
                    "id": r.id,
                    "title": r.title,
                    "path": r.path if model is Page else "/produto/" + r.slug + "/",
                    "content": (
                        r.content if model is Page else r.excerpt or r.description
                    ),
                    "image": "" if model is Page else r.image,
                    "published_at": r.seo.get("published_at", ""),
                }
            )
    items.sort(key=lambda i: (i["published_at"], i["id"]), reverse=True)
    return {
        "items": items[(page - 1) * 10 : page * 10],
        "total": len(items),
        "page": page,
        "limit": 10,
    }


@router.get("/company")
def company():
    """Dados públicos da empresa informados pelo cliente."""
    data = {
        "legal_name": COMPANY_LEGAL_NAME,
        "trade_name": COMPANY_TRADE_NAME,
        "cnpj": COMPANY_CNPJ,
        "address": COMPANY_ADDRESS,
        "email": COMPANY_EMAIL,
        "phone": COMPANY_PHONE,
        "certificate_issuer": CERTIFICATE_ISSUER,
    }
    data["complete"] = all(data[k] for k in ("legal_name", "cnpj", "address", "email"))
    return data


@router.get("/site")
def site(db=Depends(get_db)):
    return content.settings(db)


@router.get("/pages")
def pages(db=Depends(get_db)):
    return [
        {
            "id": p.id,
            "legacy_id": p.legacy_id,
            "path": p.path,
            "title": p.title,
            "template": p.template,
        }
        for p in db.scalars(
            select(Page).where(Page.status == "publish").order_by(Page.id)
        )
    ]


@router.get("/pages/resolve")
def page(
    path: str = Query("/", max_length=255),
    legacy_id: int | None = Query(None, ge=1),
    db=Depends(get_db),
):
    predicate = (
        Page.legacy_id == legacy_id
        if legacy_id
        else (
            Page.path == "/" + path.strip("/") + "/"
            if path.strip("/")
            else Page.path == "/"
        )
    )
    row = db.scalar(select(Page).where(predicate, Page.status == "publish"))
    if not row:
        raise HTTPException(404, "Página não encontrada.")
    return {
        key: getattr(row, key)
        for key in [
            "id",
            "legacy_id",
            "title",
            "path",
            "slug",
            "template",
            "content",
            "layout",
            "seo",
            "kind",
        ]
    }


@router.get("/courses")
def courses(
    search: str = Query("", max_length=120),
    category: str = Query("", max_length=200),
    taxonomy: str = Query("product_cat", pattern="^(product_cat|product_tag)$"),
    page: int = Query(1, ge=1, le=10000),
    limit: int = Query(24, ge=1, le=100),
    order: str = Query("title", pattern="^(title|recent|price|price-desc)$"),
    db=Depends(get_db),
):
    return content.courses(db, search, category, page, limit, order, taxonomy)


@router.get("/courses/{slug}")
def course(slug: str, db=Depends(get_db)):
    row = db.scalar(
        select(Course).where(Course.slug == slug, Course.status == "publish")
    )
    if not row:
        raise HTTPException(404, "Produto não encontrado.")
    return content.course_dict(row, content.course_categories(db, [row.id]))


@router.get("/categories")
def categories(db=Depends(get_db)):
    counts = dict(
        db.execute(
            select(CourseCategory.category_id, func.count())
            .join(Course)
            .where(Course.status == "publish")
            .group_by(CourseCategory.category_id)
        ).all()
    )
    counts.update(
        dict(
            db.execute(
                select(PageCategory.category_id, func.count())
                .join(Page)
                .where(Page.status == "publish")
                .group_by(PageCategory.category_id)
            ).all()
        )
    )
    return [
        {
            "id": r.id,
            "legacy_id": r.legacy_id,
            "slug": r.slug,
            "name": r.name,
            "description": r.description,
            "kind": r.kind,
            "count": counts.get(r.id, 0),
        }
        for r in db.scalars(select(Category).order_by(Category.name))
    ]


@router.get("/resolve")
def resolve(legacy_id: int = Query(..., ge=1), db=Depends(get_db)):
    page = db.scalar(
        select(Page).where(Page.legacy_id == legacy_id, Page.status == "publish")
    )
    if page:
        return {"path": page.path}
    course = db.scalar(
        select(Course).where(Course.legacy_id == legacy_id, Course.status == "publish")
    )
    if course:
        return {"path": "/produto/" + course.slug + "/"}
    raise HTTPException(404, "Conteúdo não encontrado.")


@router.get("/testimonials")
def testimonials(db=Depends(get_db)):
    return [
        {
            "id": r.id,
            "name": r.name,
            "description": r.description,
            "accessible_description": r.accessible_description,
            "video_url": r.video_url,
            "image": r.image,
        }
        for r in db.scalars(
            select(Testimonial)
            .where(Testimonial.status == "publish")
            .order_by(Testimonial.position, Testimonial.id)
        )
    ]


@router.get("/masters")
def masters(db=Depends(get_db)):
    return [
        {
            "uf": r.uf,
            "status": r.status if r.authorized else "neutral",
            "data": r.data if r.authorized and r.status == "assigned" else {},
        }
        for r in db.scalars(select(Master))
    ]


@router.get("/forms/{kind}")
def form(kind: str):
    if kind not in FORMS:
        raise HTTPException(404, "Formulário não encontrado.")
    return {**FORMS[kind], "csrf": challenge(kind)}


@router.post("/leads/{kind}", status_code=201, tags=["Formulários"])
def create_lead(
    kind: str, payload: LeadSubmission, request: Request, db=Depends(get_db)
):
    return submit(db, kind, payload, request)
