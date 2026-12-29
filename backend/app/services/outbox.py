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
    host = os.getenv("SMTP_HOST", "mail.opportunityead.com")
    sender = os.getenv("SMTP_FROM", "contato@opportunityead.com")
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
        username = os.getenv("SMTP_USERNAME", "contato@opportunityead.com")
        if username:
            smtp.login(username, os.getenv("SMTP_PASSWORD", ""))
        smtp.send_message(message)


TEAM_EMAIL = "contato@opportunityead.com"
SENSITIVE = {"password","current_password","new_password","token","cpf","card","card_number","security_code"}
def _lines(data, labels=None):
    labels=labels or {}
    return "\n".join(f"- {labels.get(k,k)}: {v}" for k,v in (data or {}).items() if v not in (None,"") and k.lower() not in SENSITIVE)
def _both(visitor, subject, visitor_body, team_body):
    sent=set()
    for to,body in [(visitor,visitor_body),(TEAM_EMAIL,team_body)]:
        if to and to.lower() not in sent:
            send_mail(to,subject,body); sent.add(to.lower())
def _visitor(name,title,protocol,data,labels=None,next_step="Nossa equipe analisará sua solicitação e entrará em contato para confirmar o próximo passo."):
    return f"Olá, {name or 'tudo bem'}!\n\nRecebemos sua solicitação de {title} pelo site da Opportunity EAD. Obrigado pela confiança.\n\nProtocolo: {protocol}\n\nDados enviados:\n{_lines(data,labels)}\n\nPróximo passo: {next_step}\n\nGuarde este e-mail como confirmação. Se precisar falar agora, chame no WhatsApp (11) 93876-9218 ou responda para contato@opportunityead.com.\n\nOpportunity EAD — Conhecimento que transforma!"
def _team(title,protocol,source,created,data,labels=None):
    return f"Olá, equipe Opportunity!\n\nNova solicitação recebida pelo site.\n\nTipo: {title}\nProtocolo: {protocol}\nOrigem: {source or 'site'}\nData/hora do registro: {created}\n\nDados informados:\n{_lines(data,labels)}\n\nPróximo passo: entrar em contato, confirmar as informações e registrar o retorno. Atendimento rápido e encantador faz a diferença."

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
        data={"name":row.name,"email":row.email,"phone":row.phone,"event":agenda.title,"start_at":local.strftime("%d/%m/%Y %H:%M"),"timezone":agenda.timezone,"status":row.status,"manage_url":link}
        labels={"name":"Nome","email":"E-mail","phone":"Telefone / WhatsApp","event":"Atendimento","start_at":"Data e horário","timezone":"Fuso horário","status":"Status","manage_url":"Gerenciar agendamento"}
        _both(row.email,"Agendamento — Opportunity EAD",_visitor(row.name,agenda.title,row.id,data,labels,"compareça no horário reservado; para remarcar ou cancelar, use o link de gerenciamento."),_team(agenda.title,row.id,"formulário de agendamento do site",row.created_at,data,labels))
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
        from app.services.leads import FORMS
        form=FORMS.get(lead.form_type,{})
        title=form.get("label",title)
        labels={k:v.get("label",k) for k,v in form.get("fields",{}).items()}
        visitor=lead.data.get("email","")
        _both(visitor,f"Solicitação recebida — {title} — Opportunity EAD",_visitor(lead.data.get("name"),title,lead.id,lead.data,labels),_team(title,lead.id,lead.source,lead.created_at,lead.data,labels))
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
            send_mail(TEAM_EMAIL,"Recuperação de senha solicitada — Opportunity EAD",f"Uma recuperação de senha foi solicitada pelo site para {user.email}. Por segurança, o link foi enviado somente ao visitante.")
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
        method = "cartão" if (order.payment_data or {}).get("method") == "card" else "Pix"
        items = ", ".join(str(i.get("title","")) for i in order.items)
        send_mail(
            billing["email"],
            f"Pagamento confirmado — protocolo #{order.id} — como começar a estudar | Opportunity EAD",
            "Olá! Seu pagamento foi confirmado. Agora é só começar.\n\n"
            f"Protocolo do pedido: #{order.id}\n"
            f"Forma de pagamento: {method}\n"
            f"Total: R$ {order.total}\n"
            f"Itens: {items}\n\n"
            "Próximo passo:\n"
            "1. Confira este e-mail, inclusive spam e lixo eletrônico, para localizar a mensagem de acesso à plataforma de treinamento.\n"
            "2. Abra o link de acesso e crie ou confirme sua senha.\n"
            "3. Entre com o mesmo e-mail usado na compra e acesse seus cursos.\n"
            "4. Nossa equipe também entra em contato pelo WhatsApp ou e-mail cadastrado para confirmar seu acesso, em até 1 dia útil.\n"
            f"5. Se não receber o acesso, fale com a equipe e informe o protocolo #{order.id}. Não pague novamente.\n\n"
            "WhatsApp da equipe: (11) 93876-9218\n"
            "E-mail: contato@opportunityead.com\n\n"
            "Guarde este e-mail e o protocolo como comprovante. Seja bem-vindo(a) à Opportunity EAD. Conhecimento que transforma!",
        )
        safe={k:billing.get(k) for k in ("first_name","last_name","email","phone","city","state")}
        safe.update({"order_id":order.id,"status":order.status,"payment_method":method,"total":str(order.total),"items":items})
        send_mail(TEAM_EMAIL,f"Pagamento confirmado — pedido {order.id} — Opportunity EAD",_team("Compra confirmada / pós-pagamento Pix/cartão",order.id,"checkout do site",order.created_at,safe))
    elif event.kind == "native_form_notification":
        from app.models import FormSubmission, NativeForm
        from app.services.native_forms import leaves
        row=db.get(FormSubmission,event.payload["submission_id"]); form=db.get(NativeForm,row.form_id) if row else None
        if not row or not form: return
        labels={f["name"]:f.get("label") or f["name"] for f in leaves(form.definition["fields"])}
        visitor=next((v for k,v in row.fields.items() if "email" in k.lower() or "e-mail" in labels.get(k,"").lower()),"")
        name=next((v for k,v in row.fields.items() if "name" in k.lower() or "nome" in labels.get(k,"").lower()),"")
        _both(visitor,f"Solicitação recebida — {form.title} — Opportunity EAD",_visitor(name,form.title,row.id,row.fields,labels),_team(form.title,row.id,"formulário do site",row.created_at,row.fields,labels))
    elif event.kind == "account_notification":
        data=event.payload.get("data",{}); title=event.payload.get("title","Atualização de conta")
        _both(data.get("email",""),f"{title} — Opportunity EAD",_visitor(data.get("name"),title,event.payload.get("protocol",event.id),data,next_step="se você não reconhece esta alteração, fale imediatamente com nossa equipe."),_team(title,event.payload.get("protocol",event.id),"formulário de conta do site",event.created_at,data))
    elif event.kind == "order_notification":
        order=db.get(Order,event.payload["order_id"])
        if not order: return
        billing=order.billing; safe={k:billing.get(k) for k in ("first_name","last_name","email","phone","address_1","number","city","state","postcode")}
        safe.update({"order_id":order.id,"status":order.status,"total":str(order.total),"items":", ".join(str(i.get("title","")) for i in order.items)})
        _both(billing.get("email",""),f"Pedido recebido #{order.id} — Opportunity EAD",_visitor(billing.get("first_name"),"compra",order.id,safe,next_step="conclua o pagamento escolhido; após a confirmação, enviaremos por e-mail as orientações para começar a estudar."),_team("Novo pedido",order.id,"checkout do site",order.created_at,safe))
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
