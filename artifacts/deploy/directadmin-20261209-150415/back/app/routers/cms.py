from pathlib import Path
from uuid import uuid4
from typing import Literal
import re
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from pydantic import BaseModel, Field, ConfigDict, field_validator, EmailStr
from sqlalchemy import select, func
from sqlalchemy.exc import IntegrityError
from app.config import MEDIA_DIR
from app.database import get_db
from app.models import (
    Page,
    PageCategory,
    Course,
    Category,
    CourseCategory,
    Setting,
    LegacyDefinition,
)
from app.schemas.admin import PageEdit, CourseEdit
from app.services.html import clean_html
from app.services.security import require_admin

router = APIRouter(
    prefix="/api/admin",
    tags=["Conteúdo e configurações"],
    dependencies=[Depends(require_admin)],
)


def safe_url(value):
    if value and (
        not value.startswith(("/", "https://"))
        or value.startswith("//")
        or any(c in value for c in "\\<>\"'")
        or any(ord(c) < 32 for c in value)
    ):
        raise ValueError("Use um caminho local ou URL HTTPS.")
    return value


def commit(db):
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            409, "Identificador já utilizado ou relacionamento inválido."
        )


class PageCreate(PageEdit):
    path: str = Field(pattern=r"^/(?:[a-z0-9-]+/)*$", max_length=255)
    kind: Literal["page", "post"] = "page"


@router.post("/pages", status_code=201)
def add_page(payload: PageCreate, db=Depends(get_db)):
    row = Page(
        path=payload.path,
        slug=payload.path.strip("/").split("/")[-1],
        title=payload.title,
        content=clean_html(payload.content),
        status=payload.status,
        kind=payload.kind,
    )
    db.add(row)
    commit(db)
    return {"id": row.id, "path": row.path}


class CourseCreate(CourseEdit):
    slug: str = Field(pattern=r"^[a-z0-9]+(?:-[a-z0-9]+)*$", max_length=200)


@router.post("/courses", status_code=201)
def add_course(payload: CourseCreate, db=Depends(get_db)):
    data = payload.model_dump()
    data["description"] = clean_html(data["description"])
    data["excerpt"] = clean_html(data["excerpt"])
    row = Course(**data)
    db.add(row)
    commit(db)
    return {"id": row.id, "slug": row.slug}


class CourseMetadata(BaseModel):
    model_config = ConfigDict(extra="forbid")
    image: str = Field(default="", max_length=500)
    image_alt: str = Field(default="", max_length=500)
    sku: str | None = Field(default=None, max_length=100)
    category_ids: list[int] = Field(default_factory=list, max_length=100)
    sold_individually: bool = True

    @field_validator("image")
    @classmethod
    def image_url(cls, value):
        return safe_url(value)


@router.get("/courses/{id}/metadata")
def get_course_metadata(id: int, db=Depends(get_db)):
    row = db.get(Course, id)
    if not row:
        raise HTTPException(404, "Produto não encontrado.")
    return {
        k: getattr(row, k) for k in ["image", "image_alt", "sku", "sold_individually"]
    } | {
        "category_ids": list(
            db.scalars(
                select(CourseCategory.category_id).where(CourseCategory.course_id == id)
            )
        )
    }


@router.put("/courses/{id}/metadata")
def course_metadata(id: int, payload: CourseMetadata, db=Depends(get_db)):
    row = db.get(Course, id)
    if not row:
        raise HTTPException(404, "Produto não encontrado.")
    selected = set(payload.category_ids)
    categories = list(
        db.scalars(
            select(Category).where(
                Category.id.in_(selected),
                Category.kind.in_(["product_cat", "product_tag"]),
            )
        )
    )
    if len(categories) != len(selected):
        raise HTTPException(422, "Categoria ou tag inválida.")
    for key, value in payload.model_dump(exclude={"category_ids"}).items():
        setattr(row, key, value)
    for link in db.scalars(
        select(CourseCategory).where(CourseCategory.course_id == id)
    ):
        if link.category_id not in selected:
            db.delete(link)
        else:
            selected.remove(link.category_id)
    for category_id in selected:
        db.add(CourseCategory(course_id=id, category_id=category_id))
    commit(db)
    return {"status": "ok"}


class PostCategories(BaseModel):
    model_config = ConfigDict(extra="forbid")
    category_ids: list[int] = Field(default_factory=list, max_length=100)


@router.get("/pages/{id}/metadata")
def get_page_metadata(id: int, db=Depends(get_db)):
    page = db.get(Page, id)
    if not page:
        raise HTTPException(404, "Página não encontrada.")
    return {
        "kind": page.kind,
        "category_ids": list(
            db.scalars(
                select(PageCategory.category_id).where(PageCategory.page_id == id)
            )
        ),
    }


@router.put("/pages/{id}/metadata")
def page_metadata(id: int, payload: PostCategories, db=Depends(get_db)):
    page = db.get(Page, id)
    if not page or page.kind != "post":
        raise HTTPException(422, "Categorias e tags editoriais se aplicam a posts.")
    selected = set(payload.category_ids)
    valid = set(
        db.scalars(
            select(Category.id).where(
                Category.id.in_(selected), Category.kind.in_(["category", "post_tag"])
            )
        )
    )
    if valid != selected:
        raise HTTPException(422, "Categoria ou tag inválida.")
    for link in db.scalars(select(PageCategory).where(PageCategory.page_id == id)):
        if link.category_id not in selected:
            db.delete(link)
        else:
            selected.remove(link.category_id)
    for category in selected:
        db.add(PageCategory(page_id=id, category_id=category))
    commit(db)
    return {"status": "ok"}


class SeoEdit(BaseModel):
    title: str = Field(default="", max_length=255)
    description: str = Field(default="", max_length=1000)
    canonical: str = Field(default="", max_length=500)

    @field_validator("canonical")
    @classmethod
    def url(cls, value):
        return safe_url(value)


@router.put("/seo/{kind}/{id}")
def seo(
    kind: Literal["pages", "courses"], id: int, payload: SeoEdit, db=Depends(get_db)
):
    row = db.get(Page if kind == "pages" else Course, id)
    if not row:
        raise HTTPException(404, "Conteúdo não encontrado.")
    row.seo = {
        **row.seo,
        "_yoast_wpseo_title": payload.title,
        "_yoast_wpseo_metadesc": payload.description,
        "_yoast_wpseo_canonical": payload.canonical,
    }
    commit(db)
    return {"status": "ok"}


class CategoryEdit(BaseModel):
    name: str = Field(min_length=1, max_length=200)
    slug: str = Field(pattern=r"^[a-z0-9]+(?:-[a-z0-9]+)*$", max_length=200)
    description: str = Field(default="", max_length=20000)
    kind: Literal["product_cat", "product_tag", "category", "post_tag"] = "product_cat"
    parent_id: int | None = None


@router.get("/categories")
def categories(db=Depends(get_db)):
    return [
        {c.name: getattr(r, c.name) for c in Category.__table__.columns}
        for r in db.scalars(select(Category).order_by(Category.name))
    ]


@router.post("/categories", status_code=201)
def add_category(payload: CategoryEdit, db=Depends(get_db)):
    if payload.parent_id and not db.get(Category, payload.parent_id):
        raise HTTPException(422, "Categoria superior inválida.")
    row = Category(**payload.model_dump())
    row.description = clean_html(row.description)
    db.add(row)
    commit(db)
    return {"id": row.id}


@router.put("/categories/{id}")
def edit_category(id: int, payload: CategoryEdit, db=Depends(get_db)):
    row = db.get(Category, id)
    if not row:
        raise HTTPException(404, "Categoria não encontrada.")
    parent = payload.parent_id
    seen = {id}
    while parent:
        if parent in seen:
            raise HTTPException(422, "Hierarquia circular.")
        seen.add(parent)
        record = db.get(Category, parent)
        if not record:
            raise HTTPException(422, "Categoria superior inválida.")
        parent = record.parent_id
    # Existing slugs define indexed public URLs. Rename needs a planned redirect migration.
    if payload.slug != row.slug:
        raise HTTPException(
            409, "A mudança de URL precisa incluir um redirecionamento."
        )
    for key, value in payload.model_dump().items():
        setattr(row, key, clean_html(value) if key == "description" else value)
    commit(db)
    return {"id": row.id}


class MenuItem(BaseModel):
    id: int = Field(gt=0)
    parent: int = Field(default=0, ge=0)
    label: str = Field(min_length=1, max_length=120)
    url: str = Field(max_length=500)

    @field_validator("url")
    @classmethod
    def url_check(cls, value):
        return safe_url(value)


class MenuEdit(BaseModel):
    items: list[MenuItem] = Field(max_length=100)


@router.get("/menus")
def menu(db=Depends(get_db)):
    row = db.get(Setting, "menu")
    return {"items": row.value if row else []}


@router.put("/menus")
def edit_menu(payload: MenuEdit, db=Depends(get_db)):
    ids = {v.id for v in payload.items}
    if len(ids) != len(payload.items):
        raise HTTPException(422, "IDs de menu duplicados.")
    parents = {v.id: v.parent for v in payload.items}
    if any(p and (p not in ids or parents[p]) for p in parents.values()):
        raise HTTPException(422, "O tema admite menu e um nível de submenu.")
    row = db.get(Setting, "menu")
    if not row:
        row = Setting(key="menu", public=True)
        db.add(row)
    row.value = [v.model_dump() for v in payload.items]
    commit(db)
    return {"items": row.value}


class SiteSettings(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    description: str = Field(default="", max_length=1000)
    whatsapp: str = Field(default="", pattern=r"^[0-9+() -]{0,30}$")
    booking_url: str = Field(default="", max_length=500)
    login_url: str = Field(default="", max_length=500)
    public_email: EmailStr | None = None
    public_phone: str = Field(default="", max_length=120)
    address: str = Field(default="", max_length=500)
    instagram_url: str = Field(default="", max_length=500)
    facebook_url: str = Field(default="", max_length=500)
    testimonials_eyebrow: str = Field(default="", max_length=120)
    testimonials_title: str = Field(default="", max_length=120)
    booking_instruction: str = Field(default="", max_length=500)
    whatsapp_message_default: str = Field(default="", max_length=500)
    whatsapp_message_representative: str = Field(default="", max_length=500)
    whatsapp_message_franchisee: str = Field(default="", max_length=500)
    whatsapp_message_products: str = Field(default="", max_length=500)
    checkout_voce_product_id: int | None = Field(default=None, gt=0)
    checkout_familia_product_id: int | None = Field(default=None, gt=0)
    checkout_eja_product_id: int | None = Field(default=None, gt=0)

    @field_validator("public_email", mode="before")
    @classmethod
    def empty_email(cls, value):
        return value or None

    @field_validator("booking_url", "login_url", "instagram_url", "facebook_url")
    @classmethod
    def url_check(cls, value):
        return safe_url(value)


@router.get("/settings")
def settings(db=Depends(get_db)):
    values = {
        r.key: r.value
        for r in db.scalars(select(Setting).where(Setting.public.is_(True)))
    }
    return {
        k: values.get(k, "")
        for k in ["name", "description", "booking_url", "login_url"]
    } | {
        k: str(values.get("public_settings", {}).get(k) or "")
        for k in SiteSettings.model_fields
        if k not in ["name", "description", "booking_url", "login_url"]
    }


@router.put("/settings")
def edit_settings(payload: SiteSettings, db=Depends(get_db)):
    for key in [
        "checkout_voce_product_id",
        "checkout_familia_product_id",
        "checkout_eja_product_id",
    ]:
        id = getattr(payload, key)
        if id:
            course = db.get(Course, id)
            if not course or course.status != "publish" or course.price is None:
                raise HTTPException(
                    422, "Vincule um produto publicado com preço para o plano."
                )
    top = {"name", "description", "booking_url", "login_url"}
    for key, value in payload.model_dump(include=top).items():
        row = db.get(Setting, key)
        if not row:
            row = Setting(key=key, public=True)
            db.add(row)
        row.value = value
    row = db.get(Setting, "public_settings")
    if not row:
        row = Setting(key="public_settings", value={}, public=True)
        db.add(row)
    row.value = {
        **row.value,
        **{
            k: str(v) if v is not None else ""
            for k, v in payload.model_dump(exclude=top).items()
        },
    }
    commit(db)
    return {"status": "ok"}


@router.get("/media")
def media():
    root = MEDIA_DIR
    return [
        {
            "url": "/media/" + p.relative_to(root).as_posix(),
            "name": p.name,
            "size": p.stat().st_size,
        }
        for p in sorted(root.rglob("*"))
        if p.is_file()
        and p.suffix.lower()
        in {".jpg", ".jpeg", ".png", ".webp", ".mp4", ".webm", ".pdf"}
    ]


@router.post("/media", status_code=201)
async def upload(file: UploadFile = File(...)):
    data = await file.read(10 * 1024 * 1024 + 1)
    if len(data) > 10 * 1024 * 1024:
        raise HTTPException(413, "O limite é 10 MB.")
    ext = Path(file.filename or "").suffix.lower()
    valid = (
        (ext in {".jpg", ".jpeg"} and data.startswith(b"\xff\xd8\xff"))
        or (ext == ".png" and data.startswith(b"\x89PNG\r\n\x1a\n"))
        or (ext == ".webp" and data[:4] == b"RIFF" and data[8:12] == b"WEBP")
        or (ext == ".pdf" and data.startswith(b"%PDF-"))
        or (ext == ".mp4" and data[4:8] == b"ftyp")
        or (ext == ".webm" and data.startswith(b"\x1a\x45\xdf\xa3"))
    )
    if not valid:
        raise HTTPException(422, "Envie JPG, PNG, WebP, PDF, MP4 ou WebM válido.")
    name = uuid4().hex + ext
    folder = MEDIA_DIR / "new"
    folder.mkdir(parents=True, exist_ok=True)
    with (folder / name).open("xb") as target:
        target.write(data)
    return {"url": "/media/new/" + name}


@router.get("/comments")
def comments(db=Depends(get_db)):
    return [
        {
            "id": r.id,
            **{
                k: v
                for k, v in r.data.items()
                if k
                in [
                    "comment_author",
                    "comment_content",
                    "comment_date",
                    "comment_post_ID",
                    "comment_approved",
                ]
            },
        }
        for r in db.scalars(
            select(LegacyDefinition).where(LegacyDefinition.source == "wp_comments")
        )
    ]


class CommentStatus(BaseModel):
    status: Literal["0", "1", "spam", "trash"]


@router.post("/comments/{id}/check-spam")
def check_spam(id: int, db=Depends(get_db)):
    from app.integrations.akismet import check_comment

    row = db.scalar(
        select(LegacyDefinition).where(LegacyDefinition.id == id).with_for_update()
    )
    if not row or row.source != "wp_comments":
        raise HTTPException(404, "Comentário não encontrado.")
    spam = check_comment(row.data)
    if spam:
        row.data = {**row.data, "comment_approved": "spam"}
        commit(db)
    return {"spam": spam, "status": row.data.get("comment_approved", "0")}


@router.patch("/comments/{id}")
def moderate_comment(id: int, payload: CommentStatus, db=Depends(get_db)):
    row = db.get(LegacyDefinition, id)
    if not row or row.source != "wp_comments":
        raise HTTPException(404, "Comentário não encontrado.")
    row.data = {**row.data, "comment_approved": payload.status}
    commit(db)
    return {"status": payload.status}
