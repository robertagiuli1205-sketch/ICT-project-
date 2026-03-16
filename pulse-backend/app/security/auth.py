from datetime import datetime, timedelta, timezone
from typing import Optional

from fastapi import Depends, HTTPException, Security, status
from fastapi.security import APIKeyHeader, HTTPAuthorizationCredentials, HTTPBearer
from jose import JWTError, jwt

from app.config.settings import get_settings


settings = get_settings()

bearer_scheme = HTTPBearer(auto_error=False)
api_key_header = APIKeyHeader(name="X-API-Key", auto_error=False)


def create_access_token(subject: str, expires_minutes: Optional[int] = None) -> str:
    """Create a signed JWT token."""

    expire_delta = timedelta(
        minutes=expires_minutes if expires_minutes is not None else settings.jwt_expiry_minutes
    )
    to_encode = {
        "sub": subject,
        "exp": datetime.now(timezone.utc) + expire_delta,
    }
    return jwt.encode(to_encode, settings.secret_key, algorithm="HS256")


def _decode_token(token: str) -> str:
    """Decode and validate JWT, returning subject."""

    try:
        payload = jwt.decode(token, settings.secret_key, algorithms=["HS256"])
    except JWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token di autenticazione non valido.",
        )

    subject: Optional[str] = payload.get("sub")
    if subject is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token di autenticazione non contiene un soggetto valido.",
        )
    return subject


async def get_current_user(
    bearer: HTTPAuthorizationCredentials = Security(bearer_scheme),
    api_key: Optional[str] = Security(api_key_header),
) -> str:
    """
    Resolve authenticated caller identity using JWT or API key.

    Order of precedence:
    1. Bearer JWT in Authorization header.
    2. API key in X-API-Key header.
    """

    if bearer and bearer.scheme.lower() == "bearer":
        return _decode_token(bearer.credentials)

    if api_key and api_key == settings.api_key_fallback:
        return "api-key-client"

    raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Credenziali di autenticazione mancanti o non valide.",
    )

