from fastapi import APIRouter, Depends, HTTPException, Query, UploadFile, File, Form
from sqlalchemy import select, func
from pydantic import BaseModel, Field
from app.database import get_db
from app.models import (
    Page,
    Course,
    Lead,
    Testimonial,
    Master,
    LegacyDefinition,
    Outbox,
    Order,
)
from app.schemas.admin import PageEdit, CourseEdit, TestimonialEdit, MasterEdit
from app.services.security import require_admin
import bleach
from app.services.html import clean_html
import json, re
from app.services.course_import import read_sheets, normalize_sheets, import_records

router = APIRouter(
    prefix="/api/admin", tags=["Administração"], dependencies=[Depends(require_admin)]
)


@router.post("/imports/courses")
async def import_courses(
    file: UploadFile = File(...), apply: bool = Form(False), db=Depends(get_db)
):
    data = await file.read(10 * 1024 * 1024 + 1)
    report = normalize_sheets(read_sheets(data, file.filename or ""))
    return import_records(db, report) if apply else report


def record(row):
    return {c.name: getattr(row, c.name) for c in row.__table__.columns}


@router.get("/summary")
def summary(db=Depends(get_db)):
    return {
        model.__tablename__.removeprefix("opportunity_"): db.scalar(
            select(func.count()).select_from(model)
        )
        for model in [Page, Course, Lead, Order, Testimonial, Master, Outbox]
    }


@router.get("/pages")
def pages(db=Depends(get_db)):
    return [record(r) for r in db.scalars(select(Page).order_by(Page.id))]


@router.patch("/pages/{id}")
def edit_page(id: int, payload: PageEdit, db=Depends(get_db)):
    row = db.get(Page, id)
    if not row:
        raise HTTPException(404, "Página não encontrada.")
    # Source template prose is edited through its structured migration content,
    # never by accepting executable HTML/JS from untrusted input.
    for key, value in payload.model_dump().items():
        setattr(row, key, clean_html(value) if key == "content" else value)
    db.commit()
    return record(row)


@router.get("/courses")
def courses(page: int = Query(1, ge=1), db=Depends(get_db)):
    return {
        "items": [
            record(r)
            for r in db.scalars(
                select(Course).order_by(Course.id).offset((page - 1) * 50).limit(50)
            )
        ],
        "total": db.scalar(select(func.count()).select_from(Course)),
    }


@router.patch("/courses/{id}")
def edit_course(id: int, payload: CourseEdit, db=Depends(get_db)):
    row = db.get(Course, id)
    if not row:
        raise HTTPException(404, "Produto não encontrado.")
    for key, value in payload.model_dump().items():
        setattr(
            row, key, clean_html(value) if key in ["description", "excerpt"] else value
        )
    db.commit()
    return record(row)


@router.get("/leads")
def leads(page: int = Query(1, ge=1), db=Depends(get_db)):
    return {
        "items": [
            record(r)
            for r in db.scalars(
                select(Lead).order_by(Lead.id.desc()).offset((page - 1) * 25).limit(25)
            )
        ],
        "total": db.scalar(select(func.count()).select_from(Lead)),
    }


class LeadStatus(BaseModel):
    status: str = Field(pattern="^(novo|em_atendimento|concluido|arquivado)$")


@router.patch("/leads/{id}")
def lead_status(id: int, payload: LeadStatus, db=Depends(get_db)):
    row = db.get(Lead, id)
    if not row:
        raise HTTPException(404, "Solicitação não encontrada.")
    row.status = payload.status
    db.commit()
    return {"status": row.status}


@router.get("/testimonials")
def testimonials(db=Depends(get_db)):
    return [
        record(r)
        for r in db.scalars(select(Testimonial).order_by(Testimonial.position))
    ]


@router.post("/testimonials", status_code=201)
def add_testimonial(payload: TestimonialEdit, db=Depends(get_db)):
    row = Testimonial(**payload.model_dump())
    db.add(row)
    db.commit()
    return record(row)


@router.put("/testimonials/{id}")
def edit_testimonial(id: int, payload: TestimonialEdit, db=Depends(get_db)):
    row = db.get(Testimonial, id)
    if not row:
        raise HTTPException(404, "Depoimento não encontrado.")
    for k, v in payload.model_dump().items():
        setattr(row, k, v)
    db.commit()
    return record(row)


@router.get("/masters")
def masters(db=Depends(get_db)):
    return [record(r) for r in db.scalars(select(Master))]


@router.put("/masters/{uf}")
def master(uf: str, payload: MasterEdit, db=Depends(get_db)):
    if uf not in {
        "AC",
        "AL",
        "AP",
        "AM",
        "BA",
        "CE",
        "DF",
        "ES",
        "GO",
        "MA",
        "MT",
        "MS",
        "MG",
        "PA",
        "PB",
        "PR",
        "PE",
        "PI",
        "RJ",
        "RN",
        "RS",
        "RO",
        "RR",
        "SC",
        "SP",
        "SE",
        "TO",
    }:
        raise HTTPException(422, "UF inválida.")
    row = db.get(Master, uf)
    if not row:
        row = Master(uf=uf)
        db.add(row)
    row.status = payload.status
    row.authorized = payload.authorized
    row.data = payload.model_dump(mode="json", exclude={"status", "authorized"})
    db.commit()
    return record(row)


@router.get("/legacy-definitions")
def legacy(db=Depends(get_db)):
    def redacted(value):
        if isinstance(value, dict):
            return {
                k: (
                    "[redigido]"
                    if re.search(
                        r"password|secret|token|credential|api.?key|^hash$", k, re.I
                    )
                    else redacted(v)
                )
                for k, v in value.items()
            }
        if isinstance(value, list):
            return [redacted(v) for v in value]
        if isinstance(value, str) and value.startswith(("{", "[")):
            try:
                return redacted(json.loads(value))
            except ValueError:
                pass
        return value

    return [
        redacted(record(r))
        for r in db.scalars(
            select(LegacyDefinition).order_by(
                LegacyDefinition.source, LegacyDefinition.legacy_id
            )
        )
    ]


@router.get("/jobs")
def jobs(db=Depends(get_db)):
    return [
        {
            "id": r.id,
            "kind": r.kind,
            "status": r.status,
            "attempts": r.attempts,
            "created_at": r.created_at,
        }
        for r in db.scalars(select(Outbox).order_by(Outbox.id.desc()).limit(100))
    ]


@router.get("/orders")
def orders(page: int = Query(1, ge=1), db=Depends(get_db)):
    return {
        "items": [
            {
                k: v
                for k, v in record(r).items()
                if k not in ["access_hash", "payment_attempt"]
            }
            for r in db.scalars(
                select(Order)
                .order_by(Order.id.desc())
                .offset((page - 1) * 25)
                .limit(25)
            )
        ],
        "total": db.scalar(select(func.count()).select_from(Order)),
    }
