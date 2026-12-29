from datetime import timedelta
import secrets
from fastapi import APIRouter, Depends, Request, Response, HTTPException
from pydantic import BaseModel, EmailStr, Field
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from app.database import get_db
from app.config import COOKIE_SECURE
from app.models import User, Session, UserToken, Outbox, now
from app.schemas import Login
from app.services.security import (
    check_origin,
    rate_limit,
    fingerprint,
    verify_password,
    hash_password,
    digest,
    current_user,
)

router = APIRouter(prefix="/api", tags=["Conta"])


def user_data(user):
    return {"id": user.id, "name": user.name, "email": user.email, "role": user.role}


@router.post("/auth/login")
def login(payload: Login, request: Request, response: Response, db=Depends(get_db)):
    check_origin(request)
    rate_limit(db, "login:" + fingerprint(request), 10, 900)
    user = db.scalar(
        select(User).where(
            User.email == str(payload.email).lower(), User.active.is_(True)
        )
    )
    # Perform a hash operation even when the account is absent.
    encoded = user.password_hash if user else "scrypt$unavailable$" + "0" * 128
    valid = verify_password(payload.password, encoded)
    if not user or not valid:
        raise HTTPException(401, "E-mail ou senha inválidos.")
    token = secrets.token_urlsafe(32)
    csrf = secrets.token_hex(32)
    db.add(
        Session(
            token_hash=digest(token),
            user_id=user.id,
            csrf=csrf,
            expires_at=now() + timedelta(hours=12),
        )
    )
    db.commit()
    response.set_cookie(
        "oe_session",
        token,
        httponly=True,
        secure=COOKIE_SECURE,
        samesite="lax",
        max_age=43200,
        path="/",
    )
    return {"user": user_data(user), "csrf": csrf}


class Register(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    email: EmailStr
    password: str = Field(min_length=12, max_length=256)


@router.post("/auth/register", status_code=201)
def register(payload: Register, request: Request, response: Response, db=Depends(get_db)):
    check_origin(request)
    rate_limit(db, "register:" + fingerprint(request), 5, 900)
    email = str(payload.email).lower()
    if db.scalar(select(User.id).where(User.email == email)):
        raise HTTPException(
            409,
            "Já existe uma conta com este e-mail. Entre ou use a recuperação de senha.",
        )
    user = User(
        name=payload.name.strip(),
        email=email,
        password_hash=hash_password(payload.password),
        role="customer",
        active=True,
        billing={},
    )
    db.add(user)
    try:
        db.flush()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            409,
            "Já existe uma conta com este e-mail. Entre ou use a recuperação de senha.",
        )
    token = secrets.token_urlsafe(32)
    csrf = secrets.token_hex(32)
    db.add(
        Session(
            token_hash=digest(token),
            user_id=user.id,
            csrf=csrf,
            expires_at=now() + timedelta(hours=12),
        )
    )
    db.add(
        Outbox(
            event_key=f"account:register:{user.id}",
            kind="account_notification",
            payload={
                "title": "Conta criada",
                "protocol": user.id,
                "data": {"name": user.name, "email": user.email, "action": "Conta criada pelo site"},
            },
        )
    )
    db.commit()
    response.set_cookie(
        "oe_session",
        token,
        httponly=True,
        secure=COOKIE_SECURE,
        samesite="lax",
        max_age=43200,
        path="/",
    )
    return {"user": user_data(user), "csrf": csrf}


@router.get("/auth/me")
def me(request: Request, user=Depends(current_user), db=Depends(get_db)):
    session = db.get(Session, digest(request.cookies["oe_session"]))
    return {"user": user_data(user), "csrf": session.csrf}


@router.post("/auth/logout")
def logout(
    request: Request, response: Response, user=Depends(current_user), db=Depends(get_db)
):
    session = db.get(Session, digest(request.cookies["oe_session"]))
    session.expires_at = now()
    db.commit()
    response.delete_cookie("oe_session", path="/")
    return {"status": "ok"}


class Forgot(BaseModel):
    email: EmailStr


class Reset(BaseModel):
    token: str = Field(min_length=30, max_length=100)
    password: str = Field(min_length=12, max_length=256)


@router.post("/auth/forgot-password")
def forgot(payload: Forgot, request: Request, db=Depends(get_db)):
    check_origin(request)
    rate_limit(db, "reset:" + fingerprint(request), 5, 900)
    user = db.scalar(
        select(User).where(
            User.email == str(payload.email).lower(), User.active.is_(True)
        )
    )
    if user:
        token = secrets.token_urlsafe(32)
        db.add(
            UserToken(
                token_hash=digest(token),
                user_id=user.id,
                expires_at=now() + timedelta(minutes=30),
            )
        )
        db.add(
            Outbox(
                event_key="reset:" + digest(token),
                kind="password_reset",
                payload={"user_id": user.id, "token": token},
            )
        )
        db.commit()
    return {
        "message": "Pedido recebido. Confira a caixa de entrada do e-mail informado: as instruções de recuperação foram encaminhadas para a conta cadastrada com esse endereço. Verifique também spam e lixo eletrônico."
    }


@router.post("/auth/reset-password")
def reset(payload: Reset, request: Request, db=Depends(get_db)):
    check_origin(request)
    rate_limit(db, "reset-use:" + fingerprint(request), 10, 900)
    token = db.scalar(
        select(UserToken)
        .where(UserToken.token_hash == digest(payload.token))
        .with_for_update()
    )
    if not token or token.used or token.expires_at < now():
        raise HTTPException(400, "Link inválido ou expirado.")
    user = db.get(User, token.user_id)
    if not user.active:
        raise HTTPException(400, "Link inválido ou expirado.")
    user.password_hash = hash_password(payload.password)
    token.used = True
    db.add(Outbox(event_key=f"account:password-reset:{user.id}:{digest(payload.token)}",kind="account_notification",payload={"title":"Senha alterada","protocol":user.id,"data":{"name":user.name,"email":user.email,"action":"Senha alterada pelo link de recuperação"}}))
    for session in db.scalars(select(Session).where(Session.user_id == user.id)):
        session.expires_at = now()
    db.commit()
    return {"message": "Senha alterada. Entre novamente na sua conta."}


@router.get("/account")
def account(user=Depends(current_user)):
    return {**user_data(user), "billing": user.billing}


class AccountEdit(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    email: EmailStr
    current_password: str = Field(min_length=1, max_length=256)
    new_password: str = Field(default="", max_length=256)


@router.patch("/account")
def edit_account(
    payload: AccountEdit,
    request: Request,
    user=Depends(current_user),
    db=Depends(get_db),
):
    rate_limit(db, "account-edit:" + fingerprint(request), 10, 900)
    if not verify_password(payload.current_password, user.password_hash):
        raise HTTPException(400, "Senha atual incorreta.")
    email = str(payload.email).lower()
    other = db.scalar(select(User.id).where(User.email == email, User.id != user.id))
    if other:
        raise HTTPException(409, "Não foi possível usar este e-mail.")
    if payload.new_password and len(payload.new_password) < 12:
        raise HTTPException(422, "A nova senha deve ter pelo menos 12 caracteres.")
    user.name = payload.name.strip()
    user.email = email
    if payload.new_password:
        user.password_hash = hash_password(payload.new_password)
        current = digest(request.cookies.get("oe_session", ""))
        for session in db.scalars(
            select(Session).where(
                Session.user_id == user.id, Session.token_hash != current
            )
        ):
            session.expires_at = now()
    db.add(Outbox(event_key=f"account:profile:{user.id}:{now().isoformat()}",kind="account_notification",payload={"title":"Dados da conta atualizados","protocol":user.id,"data":{"name":user.name,"email":user.email,"password_changed":"sim" if payload.new_password else "não"}}))
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(409, "Não foi possível usar este e-mail.")
    return user_data(user)


class AddressEdit(BaseModel):
    first_name: str = Field(min_length=1, max_length=60)
    last_name: str = Field(min_length=1, max_length=60)
    email: EmailStr
    phone: str = Field(min_length=8, max_length=30)
    address_1: str = Field(min_length=1, max_length=190)
    address_2: str = Field(default="", max_length=190)
    number: str = Field(default="", max_length=20)
    city: str = Field(min_length=1, max_length=120)
    state: str = Field(pattern=r"^[A-Z]{2}$")
    postcode: str = Field(pattern=r"^\d{8}$")
    country: str = Field(default="BR", pattern=r"^BR$")


@router.put("/account/address")
def edit_address(payload: AddressEdit, user=Depends(current_user), db=Depends(get_db)):
    user.billing = payload.model_dump(mode="json")
    db.add(Outbox(event_key=f"account:address:{user.id}:{now().isoformat()}",kind="account_notification",payload={"title":"Endereço de faturamento atualizado","protocol":user.id,"data":{"name":f"{payload.first_name} {payload.last_name}","email":str(payload.email),"phone":payload.phone,"address_1":payload.address_1,"number":payload.number,"city":payload.city,"state":payload.state,"postcode":payload.postcode}}))
    db.commit()
    return {"billing": user.billing}
