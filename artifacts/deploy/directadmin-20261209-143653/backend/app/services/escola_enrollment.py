import re
from app.integrations import escola
from app.models import Order, now


def course_reference(item):
    match = re.fullmatch(r"(\d+)(ea|cb)", str(item.get("sku", "")))
    if not match:
        raise escola.IntegrationUncertain("Unmapped course SKU")
    return match[1], match[2]


def student_payload(order):
    billing = order.billing
    return {
        "nome": billing["first_name"] + " " + billing["last_name"],
        "rua": billing["address_1"],
        "cidade": billing["city"],
        "estado": billing["state"],
        "cep": billing["postcode"],
        "email": billing["email"],
        "fone": billing["phone"],
        "numero": billing["number"],
        "cpf": billing["cpf"],
        "status": "ativo",
        "datacadastro": now().date().isoformat(),
        "obs": f"Compra Opportunity EAD #{order.id}",
        "funcionario_cadastro": "Opportunity EAD",
    }


def student_login(value):
    if not isinstance(value, dict) or value.get("login") in (None, ""):
        raise escola.IntegrationUncertain("Student identity missing")
    return str(value["login"])


def process(db, event):
    order = db.get(Order, event.payload["order_id"])
    if not order:
        return
    billing = order.billing
    references = [course_reference(item) for item in order.items]
    payload = dict(event.payload)
    login = payload.get("student_login")
    if not login:
        student = escola.call("usuarios/listar", {"email": billing["email"]})
        if isinstance(student, dict) and student.get("login") not in (None, ""):
            login = student_login(student)
        else:
            login = student_login(
                escola.call("usuarios/novo", student_payload(order))
            )
            payload["student_created"] = True
        payload["student_login"] = login
        event.payload = payload
        db.flush()
    linked = set(payload.get("linked_courses", []))
    for item, (identifier, kind) in zip(order.items, references):
        key = str(item.get("sku"))
        if key in linked:
            continue
        result = escola.call(
            "usuarios/vinculocurso",
            {
                "aluno": login,
                "idcurso": identifier if kind == "ea" else "",
                "idcombo": identifier if kind == "cb" else "",
            },
        )
        if not result:
            raise escola.IntegrationUncertain("Course link not confirmed")
        linked.add(key)
        payload["linked_courses"] = sorted(linked)
        event.payload = payload
        db.flush()
    if not payload.get("email_sent"):
        result = escola.call("usuarios/envioemail", {"aluno": login})
        if not result:
            raise escola.IntegrationUncertain("Credential email not confirmed")
        payload["email_sent"] = True
        event.payload = payload
        db.flush()
