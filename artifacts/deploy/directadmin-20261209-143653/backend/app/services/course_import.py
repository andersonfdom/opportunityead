import csv
import hashlib
import io
import re
import unicodedata
import zipfile
from collections import Counter
from openpyxl import load_workbook
from sqlalchemy import select
from fastapi import HTTPException
from app.models import Category, Course, CourseCategory, LegacyDefinition

CATEGORIES = {
    "profissionalizantes": "Profissionalizantes",
    "idiomas": "Idiomas",
    "preparatorios": "Preparatórios",
    "analise-de-perfil-comportamental": "Análise de Perfil Comportamental",
    "eja": "EJA",
    "industria": "Indústria",
}
EXPECTED = {
    "profissionalizantes": 74,
    "idiomas": 3,
    "preparatorios": 14,
    "analise-de-perfil-comportamental": 1,
    "eja": 1,
    "industria": 16,
}


def clean(value):
    return re.sub(r"\s+", " ", re.sub("<[^>]+>", "", str(value or ""))).strip()


def normalize(value):
    value = "".join(
        c
        for c in unicodedata.normalize("NFKD", clean(value))
        if not unicodedata.combining(c)
    )
    return re.sub(r"[^a-z0-9]+", " ", value.lower()).strip()


def category(value):
    value = normalize(value)
    for slug, name in CATEGORIES.items():
        if value in {normalize(slug), normalize(name)}:
            return slug
    return "eja" if value == "educacao de jovens e adultos" else None


def hours(value):
    raw = clean(value)
    fixed = re.sub(r"(?<=\d)[oO](?=\s*(?:h|hora|horas|$))", "0", raw, flags=re.I)
    match = re.search(r"\d+", fixed)
    number = min(100000, int(match[0])) if match else 0
    return number, raw != fixed or bool(match and str(number) != match[0])


def read_sheets(data, filename):
    if len(data) > 10 * 1024 * 1024:
        raise HTTPException(413, "O limite é 10 MB.")
    if filename.lower().endswith(".csv"):
        try:
            text = data.decode("utf-8-sig")
        except UnicodeDecodeError:
            text = data.decode("cp1252")
        try:
            dialect = csv.Sniffer().sniff(text[:8192], delimiters=",;\t")
        except csv.Error:
            dialect = csv.excel
        return [("CSV", list(csv.reader(io.StringIO(text), dialect)))]
    if not filename.lower().endswith(".xlsx"):
        raise HTTPException(422, "Envie CSV ou XLSX.")
    try:
        with zipfile.ZipFile(io.BytesIO(data)) as archive:
            if sum(x.file_size for x in archive.infolist()) > 100 * 1024 * 1024:
                raise HTTPException(413, "Planilha descompactada excede o limite.")
        workbook = load_workbook(io.BytesIO(data), read_only=True, data_only=True)
        output = []
        for sheet in workbook:
            if sheet.max_row > 10000 or sheet.max_column > 100:
                raise HTTPException(
                    413, "Planilha excede os limites de linhas/colunas."
                )
            output.append((sheet.title, list(sheet.iter_rows(values_only=True))))
        workbook.close()
        return output
    except (zipfile.BadZipFile, KeyError, ValueError):
        raise HTTPException(422, "Planilha inválida.")


def normalize_sheets(sheets):
    report = {
        "records": [],
        "errors": [],
        "spelling_warnings": [],
        "hours_corrections": [],
        "original_rows": [],
    }
    seen = set()
    hour_headers = {"horas", "hora", "carga horaria", "carga horaria total", "duracao"}
    course_headers = {
        "curso",
        "cursos",
        "nome",
        "nome curso",
        "nome do curso",
        "produto",
        "produtos",
        "treinamento",
    }
    category_headers = {
        "categoria",
        "categorias",
        "categoria curso",
        "categoria do curso",
    }

    def add(sheet, index, title, raw_hours, slug):
        if not title and not clean(raw_hours):
            return
        count, corrected = hours(raw_hours)
        key = hashlib.sha256((str(slug) + "|" + normalize(title)).encode()).hexdigest()
        context = {"sheet": sheet, "row": index + 1, "course": title}
        if not title or not slug or not count or key in seen:
            report["errors"].append(
                {
                    **context,
                    "message": "Produto/categoria/carga horária inválido ou produto duplicado.",
                }
            )
            return
        seen.add(key)
        report["records"].append(
            {"title": title, "slug": slug, "hours": count, "key": key, "row": index + 1}
        )
        report["original_rows"].append(
            {**context, "category": slug, "hours": clean(raw_hours)}
        )
        if corrected:
            report["hours_corrections"].append(
                {**context, "from": clean(raw_hours), "to": count}
            )
        if any(
            word in normalize(title)
            for word in [
                "acsses",
                "corel drawl x8",
                "photshop cc",
                "java script",
                "auto cad",
            ]
        ):
            report["spelling_warnings"].append(context)

    for sheet, rows in sheets:
        matrix = None
        header = None
        for index, row in enumerate(rows[:30]):
            pairs = [
                (col, col + 1, category(value))
                for col, value in enumerate(row[:-1])
                if category(value) and normalize(row[col + 1]) in hour_headers
            ]
            if pairs:
                matrix = (index, pairs)
                break
        if matrix:
            start, pairs = matrix
            for index, row in enumerate(rows[start + 1 :], start + 1):
                for title_col, hours_col, slug in pairs:
                    add(
                        sheet,
                        index,
                        clean(row[title_col]) if title_col < len(row) else "",
                        row[hours_col] if hours_col < len(row) else "",
                        slug,
                    )
            continue
        for index, row in enumerate(rows[:30]):
            labels = [normalize(v) for v in row]
            cols = {
                key: next((i for i, v in enumerate(labels) if v in choices), None)
                for key, choices in [
                    ("course", course_headers),
                    ("hours", hour_headers),
                    ("category", category_headers),
                ]
            }
            if cols["course"] is not None and cols["hours"] is not None:
                header = (index, cols)
                break
        if header is None:
            report["errors"].append(
                {"sheet": sheet, "message": "Cabeçalho não encontrado."}
            )
            continue
        start, cols = header
        last_category = category(sheet)
        for index, row in enumerate(rows[start + 1 :], start + 1):

            def cell(key):
                col = cols[key]
                return row[col] if col is not None and col < len(row) else ""

            title = clean(cell("course"))
            raw_hours = cell("hours")
            last_category = category(cell("category")) or last_category
            if category(title) and not clean(raw_hours):
                last_category = category(title)
                continue
            add(sheet, index, title, raw_hours, last_category)
    return report


def import_records(db, report):
    report["created"] = 0
    report["updated"] = 0
    for row in report["records"]:
        cat = db.scalar(select(Category).where(Category.slug == row["slug"]))
        if not cat:
            raise HTTPException(409, "Categoria aprovada não foi migrada.")
        course = db.scalar(
            select(Course).where(Course.source_key == row["key"]).with_for_update()
        )
        if not course:
            slug = normalize(row["title"]).replace(" ", "-")
            if db.scalar(select(Course.id).where(Course.slug == slug)):
                slug += "-" + row["key"][:8]
            course = Course(
                source_key=row["key"],
                slug=slug,
                title=row["title"],
                status="publish",
                sku="OPP-" + row["key"][:12].upper(),
                sold_individually=True,
                virtual=True,
            )
            db.add(course)
            db.flush()
            report["created"] += 1
        else:
            report["updated"] += 1
        course.title = row["title"]
        course.hours = row["hours"]
        if not db.get(CourseCategory, (course.id, cat.id)):
            db.add(CourseCategory(course_id=course.id, category_id=cat.id))
    report["totals"] = dict(Counter(r["slug"] for r in report["records"]))
    report["expected_totals"] = EXPECTED
    db.commit()
    return report
