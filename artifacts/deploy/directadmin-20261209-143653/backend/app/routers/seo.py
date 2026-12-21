from xml.sax.saxutils import escape
from fastapi import APIRouter, Depends
from fastapi.responses import Response, PlainTextResponse
from sqlalchemy import select
from app.config import PUBLIC_URL
from app.database import get_db
from app.models import Page, Course, Category

router = APIRouter(tags=["SEO"])


@router.get("/robots.txt", include_in_schema=False)
@router.get("/api/robots.txt", include_in_schema=False)
def robots():
    return PlainTextResponse(
        "User-agent: *\nDisallow: /api/\nDisallow: /administracao/\nDisallow: /minha-conta/\nDisallow: /carrinho/\nDisallow: /finalizar-compra/\nSitemap: "
        + PUBLIC_URL
        + "/sitemap.xml\n"
    )


@router.get("/sitemap.xml", include_in_schema=False)
@router.get("/api/sitemap.xml", include_in_schema=False)
def sitemap(db=Depends(get_db)):
    private = {"cart", "checkout", "account"}
    paths = [
        p.path
        for p in db.scalars(select(Page).where(Page.status == "publish"))
        if p.template not in private
    ]
    paths += [
        "/produto/" + c.slug + "/"
        for c in db.scalars(select(Course).where(Course.status == "publish"))
    ]
    bases = {
        "product_cat": "categoria-curso",
        "product_tag": "product-tag",
        "category": "category",
        "post_tag": "tag",
    }
    paths += [
        "/" + bases[c.kind] + "/" + c.slug + "/"
        for c in db.scalars(select(Category))
        if c.kind in bases
    ]
    xml = '<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
    xml += (
        "".join(
            "<url><loc>" + escape(PUBLIC_URL.rstrip("/") + p) + "</loc></url>"
            for p in sorted(set(paths))
        )
        + "</urlset>"
    )
    return Response(xml, media_type="application/xml")
