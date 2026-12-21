
from datetime import datetime, timedelta, timezone
from uuid import UUID

from jose import jwt, JWTError
from pwdlib import PasswordHash

from app.core.config import settings


password_hash = PasswordHash.recommended()


def hash_password(password: str) -> str:
    return password_hash.hash(password)


def verify_password(
    plain_password: str,
    hashed_password: str,
) -> bool:
    return password_hash.verify(
        plain_password,
        hashed_password,
    )


def create_access_token(
    user_id: UUID,
    school_id: UUID | None = None,
) -> str:

    now = datetime.now(timezone.utc)

    expires = now + timedelta(
        minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES
    )

    payload = {
        "sub": str(user_id),
        "type": "access",
        "iat": now,
        "exp": expires,
    }

    if school_id is not None:
        payload["school_id"] = str(school_id)

    return jwt.encode(
        payload,
        settings.SECRET_KEY,
        algorithm=settings.ALGORITHM,
    )


def decode_access_token(token: str) -> dict:

    payload = jwt.decode(
        token,
        settings.SECRET_KEY,
        algorithms=[settings.ALGORITHM],
        options={
            "verify_signature": True,
            "verify_exp": True,
            "verify_iat": True,
        },
    )

    if not isinstance(payload, dict):
        raise JWTError("Invalid token payload")

    # Require essential claims.
    if not payload.get("sub"):
        raise JWTError("Missing subject claim")

    if "exp" not in payload:
        raise JWTError("Missing expiration claim")

    if payload.get("type") != "access":
        raise JWTError("Invalid token type")

    # Validate UUID claims.
    try:
        UUID(payload["sub"])

        if payload.get("school_id") is not None:
            UUID(payload["school_id"])

    except (ValueError, TypeError, AttributeError):
        raise JWTError("Invalid token identifier")

    return payload
