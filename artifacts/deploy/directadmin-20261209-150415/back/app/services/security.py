import hashlib
import hmac
import secrets
import time
import ipaddress
from fastapi import HTTPException, Request, Depends
from sqlalchemy import select
from app.config import APP_SECRET, CORS_ORIGINS, PUBLIC_URL
from app.database import get_db
from app.models import RateLimit, Session, User, now


def digest(value):
    return hashlib.sha256(value.encode()).hexdigest()


def fingerprint(request):
    # Only the internal proxy can sign a client identity; other forwarded headers are ignored.
    peer = request.client.host if request.client else "unknown"
    claimed = request.headers.get("x-oe-client", "")
    signature = request.headers.get("x-oe-client-signature", "")
    expected = hmac.new(
        APP_SECRET.encode(), ("client:" + claimed).encode(), hashlib.sha256
    ).hexdigest()
    try:
        if claimed and hmac.compare_digest(signature, expected):
            peer = str(ipaddress.ip_address(claimed))
    except ValueError:
        pass
    return hmac.new(APP_SECRET.encode(), peer.encode(), hashlib.sha256).hexdigest()


def check_origin(request: Request):
    origin = request.headers.get("origin")
    if origin and origin not in {*CORS_ORIGINS, PUBLIC_URL}:
        raise HTTPException(403, "Origem não permitida.")


def challenge(kind):
    body = f"{kind}:{int(time.time())+3600}:{secrets.token_hex(16)}"
    signature = hmac.new(APP_SECRET.encode(), body.encode(), hashlib.sha256).hexdigest()
    return body + ":" + signature


def verify_challenge(token, kind):
    try:
        form, expires, nonce, signature = token.rsplit(":", 3)
        body = f"{form}:{expires}:{nonce}"
        expected = hmac.new(
            APP_SECRET.encode(), body.encode(), hashlib.sha256
        ).hexdigest()
        valid = (
            form == kind
            and int(expires) >= time.time()
            and int(expires) <= time.time() + 3601
            and hmac.compare_digest(signature, expected)
        )
    except (ValueError, TypeError):
        valid = False
    if not valid:
        raise HTTPException(403, "Recarregue o formulário e tente novamente.")


def rate_limit(db, key, maximum=5, window=900):
    dialect = db.bind.dialect.name
    if dialect == "mysql":
        from sqlalchemy.dialects.mysql import insert

        stmt = insert(RateLimit).values(key=key, attempts=[])
        db.execute(stmt.on_duplicate_key_update(key=stmt.inserted.key))
    else:
        from sqlalchemy.dialects.sqlite import insert

        db.execute(
            insert(RateLimit).values(key=key, attempts=[]).on_conflict_do_nothing()
        )
    record = db.scalar(select(RateLimit).where(RateLimit.key == key).with_for_update())
    timestamp = time.time()
    attempts = [t for t in record.attempts if t > timestamp - window]
    if len(attempts) >= maximum:
        db.rollback()
        raise HTTPException(
            429,
            "Aguarde antes de tentar novamente.",
            headers={"Retry-After": str(window)},
        )
    record.attempts = attempts + [timestamp]
    db.commit()


def hash_password(password):
    salt = secrets.token_hex(16)
    hashed = hashlib.scrypt(
        password.encode(), salt=salt.encode(), n=16384, r=8, p=1
    ).hex()
    return f"scrypt${salt}${hashed}"


def verify_password(password, encoded):
    try:
        scheme, salt, expected = encoded.split("$")
        if scheme != "scrypt":
            return False
        actual = hashlib.scrypt(
            password.encode(), salt=salt.encode(), n=16384, r=8, p=1
        ).hex()
        return hmac.compare_digest(actual, expected)
    except (ValueError, TypeError):
        return False


def optional_user(request: Request, db):
    token = request.cookies.get("oe_session", "")
    record = db.get(Session, digest(token)) if token else None
    user = (
        db.get(User, record.user_id) if record and record.expires_at > now() else None
    )
    return user if user and user.active else None


def current_user(request: Request, db=Depends(get_db)):
    user = optional_user(request, db)
    record = db.get(Session, digest(request.cookies.get("oe_session", "")))
    if not user or not user.active:
        raise HTTPException(401, "Entre na sua conta.")
    if request.method not in {"GET", "HEAD", "OPTIONS"}:
        check_origin(request)
        if not hmac.compare_digest(
            request.headers.get("x-csrf-token", ""), record.csrf
        ):
            raise HTTPException(403, "Recarregue a página e tente novamente.")
    return user


def require_admin(user=Depends(current_user)):
    if user.role != "admin":
        raise HTTPException(403, "Acesso restrito à administração.")
    return user
