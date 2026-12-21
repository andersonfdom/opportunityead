import bleach

TAGS = {
    "p",
    "br",
    "div",
    "span",
    "strong",
    "b",
    "em",
    "i",
    "u",
    "s",
    "ul",
    "ol",
    "li",
    "blockquote",
    "h1",
    "h2",
    "h3",
    "h4",
    "h5",
    "h6",
    "a",
    "img",
    "figure",
    "figcaption",
    "table",
    "thead",
    "tbody",
    "tr",
    "th",
    "td",
    "hr",
}


def clean_html(value):
    return bleach.clean(
        value,
        tags=TAGS,
        attributes={
            "a": ["href", "title", "rel"],
            "img": ["src", "alt", "width", "height", "loading"],
            "*": ["class", "id"],
        },
        protocols=["http", "https", "mailto", "tel"],
        strip=True,
    )
