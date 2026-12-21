import logging
import time
from fastapi import FastAPI, Request, Depends
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from app.config import CORS_ORIGINS, validate_config
from app.database import get_db
from app.routers import public, auth, commerce, admin, seo, cms, coupons, integrations
from app.routers import native_plugins

validate_config()
logger = logging.getLogger("opportunity.api")
app = FastAPI(
    title="Opportunity EAD",
    version="0.1.0",
    docs_url="/api/docs",
    redoc_url="/api/redoc",
    openapi_url="/api/openapi.json",
)
app.include_router(public.router)
app.include_router(auth.router)
app.include_router(commerce.router)
app.include_router(admin.router)
app.include_router(seo.router)
app.include_router(cms.router)
app.include_router(coupons.router)
app.include_router(integrations.router)
app.include_router(native_plugins.router)


@app.middleware("http")
async def guards(request: Request, call_next):
    if request.method in {"POST", "PUT", "PATCH"}:
        chunks = []
        size = 0
        limit = (
            11 * 1024 * 1024
            if request.url.path.startswith(("/api/admin/imports/", "/api/admin/media"))
            else 100000
        )
        async for chunk in request.stream():
            size += len(chunk)
            if size > limit:
                return JSONResponse(
                    {"detail": "Solicitação muito grande."}, status_code=413
                )
            chunks.append(chunk)
        request._body = b"".join(chunks)
    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    response.headers["X-Frame-Options"] = "SAMEORIGIN"
    response.headers["Cache-Control"] = "no-store"
    return response


app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=[
        "Content-Type",
        "X-CSRF-Token",
        "X-Order-Token",
        "X-Booking-Token",
        "Idempotency-Key",
    ],
)


@app.exception_handler(SQLAlchemyError)
async def database_error(request, exc):
    logger.error("database_failure type=%s", type(exc).__name__)
    return JSONResponse(
        {"detail": "Serviço temporariamente indisponível. Tente novamente."},
        status_code=503,
    )


@app.exception_handler(RequestValidationError)
async def validation_error(request, exc):
    return JSONResponse(
        {
            "detail": "Confira os campos informados.",
            "errors": [
                {
                    "field": ".".join(map(str, e["loc"][1:])),
                    "message": "Valor inválido.",
                }
                for e in exc.errors()
            ],
        },
        status_code=422,
    )


@app.exception_handler(Exception)
async def unexpected_error(request, exc):
    logger.error("request_failure type=%s", type(exc).__name__)
    return JSONResponse(
        {"detail": "Não foi possível concluir a solicitação."}, status_code=500
    )


@app.get("/api", include_in_schema=False)
@app.get("/api/", include_in_schema=False)
def api_root():
    return {"status": "ok", "service": "Opportunity EAD API", "docs": "/api/docs"}


@app.get("/api/health", tags=["Sistema"])
def health(db=Depends(get_db)):
    db.execute(text("SELECT 1"))
    return {"status": "ok", "database": "connected"}
