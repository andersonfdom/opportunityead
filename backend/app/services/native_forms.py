"""Contracts recovered from the five configured Fluent Forms, without PHP runtime."""

import re
from email_validator import validate_email, EmailNotValidError
from fastapi import HTTPException


def compile_fields(source, prefix=""):
    fields = []
    for item in source:
        element = item["element"]
        attributes = item.get("attributes") or {}
        settings = item.get("settings") or {}
        conditions = settings.get("conditional_logics") or {}
        if isinstance(conditions, dict) and conditions.get("status"):
            raise ValueError("Conditional field requires explicit migration")
        if element == "container":
            fields.append(
                {
                    "type": "columns",
                    "columns": [
                        compile_fields(col["fields"], prefix) for col in item["columns"]
                    ],
                }
            )
        elif element == "input_name":
            fields.append(
                {
                    "type": "columns",
                    "columns": [
                        compile_fields([f], prefix + attributes["name"] + ".")
                        for f in item["fields"].values()
                        if f.get("settings", {}).get("visible", True)
                    ],
                }
            )
        elif element == "custom_submit_button":
            fields.append({"type": "submit", "label": settings["button_ui"]["text"]})
        elif element in {"input_text", "input_email", "textarea", "select"}:
            fields.append(
                {
                    "name": prefix + attributes["name"],
                    "type": {
                        "input_email": "email",
                        "textarea": "textarea",
                        "select": "select",
                    }.get(element, "text"),
                    "label": settings.get("label")
                    or settings.get("admin_field_label")
                    or attributes.get("placeholder", ""),
                    "placeholder": attributes.get(
                        "placeholder", settings.get("placeholder", "")
                    ),
                    "required": bool(
                        settings.get("validation_rules", {})
                        .get("required", {})
                        .get("value")
                    ),
                    "max_length": int(
                        attributes.get("maxlength")
                        or (10000 if element == "textarea" else 500)
                    ),
                    "mask": attributes.get("data-mask", ""),
                    "options": [
                        {"label": o["label"], "value": o.get("value") or o["label"]}
                        for o in settings.get("advanced_options", [])
                    ],
                }
            )
        else:
            raise ValueError("Unsupported source field: " + element)
    return fields


def leaves(fields):
    for field in fields:
        if field["type"] == "columns":
            for column in field["columns"]:
                yield from leaves(column)
        elif field["type"] != "submit":
            yield field


def validate(definition, submitted):
    contract = {f["name"]: f for f in leaves(definition["fields"])}
    if set(submitted) - set(contract):
        raise HTTPException(422, "Campo desconhecido.")
    output, errors = {}, []
    for name, field in contract.items():
        value = str(submitted.get(name, "")).strip()
        invalid = (
            bool(field["required"] and not value) or len(value) > field["max_length"]
        )
        if value and field["type"] == "email":
            try:
                value = validate_email(value, check_deliverability=False).normalized
            except EmailNotValidError:
                invalid = True
        if value and field["type"] == "select":
            invalid |= value not in {o["value"] for o in field["options"]}
        if value and field.get("mask"):
            digits = re.sub(r"\D", "", value)
            invalid |= len(digits) != field["mask"].count("9")
            if not invalid:
                iterator = iter(digits)
                value = "".join(
                    next(iterator) if ch == "9" else ch for ch in field["mask"]
                )
        if invalid:
            errors.append({"field": name, "message": "Confira este campo."})
        output[name] = value
    if errors:
        raise HTTPException(
            422, {"message": "Confira os campos informados.", "errors": errors}
        )
    return output
