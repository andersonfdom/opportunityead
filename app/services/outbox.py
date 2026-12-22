import os
import smtplib
import ssl
import httpx
from email.message import EmailMessage
from urllib.parse import quote
from datetime import timedelta
from sqlalchemy import select
from app.config import COMPANY_EMAIL, INTEGRATIONS_ENABLED, PUBLIC_URL
from app.database import SessionLocal
from app.models import Outbox, Lead, User, Order, now
from app.integrations import escola


def send_mail(to, subject, body):
    host = os.getenv("SMTP_HOST", "")
    sender = os.getenv("SMTP_FROM", "")
    if not host or not sender or not to:
        raise escola.IntegrationUnavailable("SMTP configuration missing")
    message = EmailMessage()
    message["From"] = sender
    message["To"] = to
    message["Subject"] = subject
    message.set_content(body)
    with smtplib.SMTP(host, int(os.getenv("SMTP_PORT", "587")), timeout=20) as smtp:
        smtp.ehlo()
        smtp.starttls(
            context=ssl.create_default_context(cafile=os.getenv("SMTP_CA_FILE") or None)
        )
        smtp.ehlo()
        username = os.getenv("SMTP_USERNAME", "")
        if username:
            smtp.login(username, os.getenv("SMTP_PASSWORD", ""))
        smtp.send_message(message)


def process(db, event):
    if event.kind == "booking_notification":
        from app.models import Booking, BookingEvent
        from app.services.booking import token
        from datetime import timezone
        from zoneinfo import ZoneInfo

        row = db.get(Booking, event.payload["booking_id"])
        if not row or row.revision != event.payload["revision"]:
            return
        agenda = db.get(BookingEvent, row.event_id)
        local = row.start_at.replace(tzinfo=timezone.utc).astimezone(
            ZoneInfo(agenda.timezone)
        )
        link = (
            PUBLIC_URL
            + "/?fluent-booking=booking&booking_id="
            + str(row.id)
            + "&token="
            + token(row)
        )
        body = (
            agenda.title
            + "\nHorário: "
            + local.strftime("%d/%m/%Y %H:%M")
            + " ("
            + agenda.timezone
            + ")\nStatus: "
            + row.status
            + "\nGerenciar agendamento: "
            + link
        )
        send_mail(row.email, "Agendamento — Opportunity EAD", body)
    elif event.kind == "catalog_sync":
        from app.services.escola_catalog import sync

        event.payload = sync(db)
    elif event.kind == "lead_notification":
        lead = db.get(Lead, event.payload["lead_id"])
        if not lead:
            return
        labels = {
            "scheduling_request": "Agendamento de atendimento",
            "video_call": "Chamada de vídeo",
        }
        title = labels.get(lead.form_type, lead.form_type)
        body = (
            "Olá, equipe Opportunity!\n\n"
            "Uma nova solicitação chegou pelo site e merece um atendimento encantador.\n\n"
            f"Tipo: {title}\nProtocolo: {lead.id}\nOrigem: {lead.source or 'site'}\n"
            f"Data/hora do registro: {lead.created_at}\n\nDados informados:\n"
            + "\n".join(f"- {k}: {v}" for k, v in lead.data.items() if v)
            + "\n\nPróximo passo: confirmar com a pessoa o melhor dia e horário e registrar o retorno.\n"
            "WhatsApp da equipe: (11) 93876-9218\nE-mail: contato@opportunityead.com"
        )
        recipient = os.getenv("LEAD_EMAIL", "") or COMPANY_EMAIL or "contato@opportunityead.com"
        send_mail(recipient, f"Nova solicitação pelo site — {title} — Opportunity EAD", body)
        lead.notification_status = "sent"
    elif event.kind == "password_reset":
        user = db.get(User, event.payload["user_id"])
        if user and user.active:
            url = PUBLIC_URL + "/minha-conta/?reset=" + quote(event.payload["token"])
            send_mail(
                user.email,
                "Recuperação de acesso — Opportunity EAD",
                "Use este link em até 30 minutos para alterar sua senha:\n" + url,
            )
        event.payload = {"user_id": event.payload["user_id"]}
    elif event.kind in {"enrollment", "enrollment_cancel"}:
        order = db.get(Order, event.payload["order_id"])
        if not order:
            return
        if event.kind == "enrollment" and order.status not in {
            "processing",
            "completed",
        }:
            return
        billing = order.billing
        student = escola.call("usuarios/listar", {"email": billing["email"]})
        if event.kind == "enrollment_cancel":
            if isinstance(student, dict) and student.get("login"):
                allowed = [
                    "nome",
                    "fone",
                    "email",
                    "cpf",
                    "rg",
                    "responsavel",
                    "rua",
                    "bairro",
                    "estado",
                    "cidade",
                    "numero",
                    "nascimento",
                    "obs",
                    "rg_responsavel",
                    "cpf_responsavel",
                    "cep",
                    "fone2",
                    "polo",
                    "apostila",
                    "vendedor",
                    "datafinal",
                    "certificado",
                    "bolsista",
                    "sexo",
                ]
                data = {k: student[k] for k in allowed if k in student}
                escola.call(
                    "usuarios/editar",
                    {**data, "id_aluno": student["login"], "status": "bloqueado"},
                )
            return
        from app.services.escola_enrollment import process as enroll

        enroll(db, event)
        send_mail(
            billing["email"],
            "Pagamento confirmado — como começar a estudar | Opportunity EAD",
            "Olá! Seu pagamento foi confirmado.\n\n"
            "Como começar a estudar:\n"
            "1. Confira este e-mail, inclusive spam e lixo eletrônico, para localizar a mensagem de acesso à plataforma de treinamento.\n"
            "2. Abra o link de acesso e crie ou confirme sua senha.\n"
            "3. Entre com o mesmo e-mail usado na compra e acesse seus cursos.\n"
            "4. Guarde este e-mail como comprovante das orientações iniciais.\n\n"
            "Não recebeu o acesso ou precisa de ajuda? Fale com nossa equipe pelo WhatsApp (11) 93876-9218 "
            "ou pelo e-mail contato@opportunityead.com.\n\n"
            "Seja bem-vindo(a) à Opportunity EAD. Conhecimento que transforma!",
        )
    else:
        raise escola.IntegrationUnavailable("Unknown event type")


def run_once():
    if not INTEGRATIONS_ENABLED:
        return {"status": "disabled"}
    # Persist a claim before external side effects. If the worker dies after a
    # provider accepted a request, the job remains running for reconciliation;
    # it is never silently replayed against a non-idempotent enrollment API.
    with SessionLocal.begin() as db:
        event = db.scalar(
            select(Outbox)
            .where(Outbox.status == "pending", Outbox.available_at <= now())
            .order_by(Outbox.id)
            .with_for_update(skip_locked=True)
            .limit(1)
        )
        if not event:
            return {"status": "idle"}
        event.attempts += 1
        event.status = "running"
        event_id = event.id
    with SessionLocal.begin() as db:
        event = db.scalar(select(Outbox).where(Outbox.id == event_id).with_for_update())
        if event.status != "running":
            return {"status": event.status, "event_id": event.id}
        try:
            process(db, event)
            event.status = "sent"
        except escola.IntegrationUnavailable:
            event.status = "pending"
            event.available_at = now() + timedelta(minutes=15)
        except (
            escola.IntegrationUncertain,
            smtplib.SMTPException,
            OSError,
            httpx.HTTPError,
        ):
            event.status = "needs_review"
        except Exception:
            # Keep provider details and secrets out of logs and CLI responses.
            event.status = "needs_review"
        return {"status": event.status, "event_id": event.id}
