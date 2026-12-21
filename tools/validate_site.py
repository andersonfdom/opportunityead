"""Read-only acceptance probes against the new site; never submit client data."""

import asyncio, json, re
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit, urljoin
import httpx

ROOT = Path(__file__).resolve().parents[1]
BASE = "http://localhost:5173"


class Document(HTMLParser):
    def __init__(self):
        super().__init__()
        self.h1 = 0
        self.canonical = []
        self.links = set()
        self.images = set()
        self.ids = set()
        self.title = False

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "h1":
            self.h1 += 1
        if tag == "title":
            self.title = True
        if a.get("id"):
            self.ids.add(a["id"])
        if tag == "a" and a.get("href"):
            self.links.add(a["href"])
        if tag == "img" and a.get("src"):
            self.images.add(a["src"])
        if tag == "link" and a.get("rel") == "canonical":
            self.canonical.append(a.get("href"))


async def main():
    async with httpx.AsyncClient(
        base_url=BASE, timeout=60, limits=httpx.Limits(max_connections=4)
    ) as client:
        pages = (await client.get("/api/pages")).json()
        courses = []
        for page in [1, 2]:
            courses.extend(
                (
                    await client.get(
                        "/api/courses", params={"limit": 100, "page": page}
                    )
                ).json()["items"]
            )
        categories = (await client.get("/api/categories")).json()
        paths = sorted(
            {p["path"] for p in pages}
            | {c["path"] for c in courses}
            | {
                "/"
                + {
                    "product_cat": "categoria-curso",
                    "product_tag": "product-tag",
                    "category": "category",
                    "post_tag": "tag",
                }[c["kind"]]
                + "/"
                + c["slug"]
                + "/"
                for c in categories
                if c["kind"] in {"product_cat", "product_tag", "category", "post_tag"}
            }
        )
        semaphore = asyncio.Semaphore(4)
        docs = {}
        results = []

        async def check(path):
            async with semaphore:
                response = await client.get(path)
                doc = Document()
                doc.feed(response.text)
                docs[path] = doc
                return {
                    "path": path,
                    "http": response.status_code,
                    "h1": doc.h1,
                    "canonical": len(doc.canonical),
                    "title": doc.title,
                    "ssr": bool(re.search(r"<main\b", response.text)),
                }

        results = await asyncio.gather(*(check(path) for path in paths))
        media = sorted(
            {src for doc in docs.values() for src in doc.images if src.startswith("/")}
        )

        async def check_media(src):
            async with semaphore:
                response = await client.head(src)
                return {"path": src, "http": response.status_code}

        media_results = await asyncio.gather(*(check_media(src) for src in media))
        redirects = []
        for item in [pages[0], pages[-1], courses[0], courses[-1]]:
            response = await client.get(
                "/?"
                + ("page_id" if "template" in item else "p")
                + "="
                + str(item["legacy_id"])
            )
            redirects.append(
                {
                    "id": item["legacy_id"],
                    "http": response.status_code,
                    "location": response.headers.get("location"),
                }
            )
        missing_links = []
        for path, doc in docs.items():
            for href in doc.links:
                target = urlsplit(urljoin(BASE + path, href))
                if target.netloc != "localhost:5173":
                    continue
                if target.path in docs:
                    if target.fragment and target.fragment not in docs[target.path].ids:
                        missing_links.append(
                            {"page": path, "href": href, "reason": "anchor"}
                        )
                elif (
                    target.path not in media
                    and target.path not in ["/administracao/"]
                    and not target.path.startswith("/api/")
                ):
                    missing_links.append(
                        {"page": path, "href": href, "reason": "not_public_route"}
                    )
        not_found = await client.get("/rota-que-nao-existe/")
        draft = await client.get("/politica-de-privacidade/")
        report = {
            "pages": results,
            "images": media_results,
            "redirects": redirects,
            "unresolved_links": missing_links,
            "unknown_route_http": not_found.status_code,
            "draft_http": draft.status_code,
            "summary": {
                "routes": len(results),
                "route_failures": sum(
                    r["http"] != 200
                    or r["h1"] != 1
                    or r["canonical"] != 1
                    or not r["ssr"]
                    for r in results
                ),
                "images": len(media_results),
                "image_failures": sum(r["http"] != 200 for r in media_results),
                "unresolved_links": len(missing_links),
            },
        }
        (ROOT / "docs/audit/site-validation.json").write_text(
            json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8"
        )
        print(json.dumps(report["summary"]))


if __name__ == "__main__":
    asyncio.run(main())
