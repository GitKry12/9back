from datetime import datetime, timedelta, timezone

import jwt
from pwdlib import PasswordHash

from config import settings

ISSUER = "course-catalog-api"
ALGORITHM = "HS256"

password_hash = PasswordHash.recommended()
DUMMY_HASH = password_hash.hash("unused-login-placeholder")


def create_access_token(user_id: int) -> str:
    now = datetime.now(timezone.utc)
    claims = {"sub": str(user_id), "iss": ISSUER, "iat": now,
              "exp": now + timedelta(minutes=settings.access_token_minutes)}
    return jwt.encode(claims, settings.secret_key, algorithm=ALGORITHM)


def read_access_token(token: str) -> int:
    claims = jwt.decode(token, settings.secret_key, algorithms=[ALGORITHM], issuer=ISSUER,
                        options={"require": ["sub", "iss", "iat", "exp"]})
    try:
        user_id = int(claims["sub"])
    except (TypeError, ValueError):
        raise jwt.InvalidTokenError("Invalid subject") from None
    if not 0 < user_id < 2**63:
        raise jwt.InvalidTokenError("Invalid subject")
    return user_id
