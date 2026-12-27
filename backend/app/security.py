"""Password hashing and short-lived access token primitives."""

from datetime import datetime, timedelta, timezone
import hashlib
import secrets

import jwt
from argon2 import PasswordHasher
from argon2.exceptions import InvalidHashError, VerificationError

_password_hasher = PasswordHasher()


def new_refresh_token() -> tuple[str, str]:
    token = secrets.token_urlsafe(48)
    return token, refresh_token_digest(token)


def refresh_token_digest(token: str) -> str:
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def hash_password(password: str) -> str:
    if not 12 <= len(password) <= 256:
        raise ValueError("Password must contain 12 to 256 characters")
    return _password_hasher.hash(password)


def verify_password(password: str, encoded_hash: str) -> bool:
    try:
        return _password_hasher.verify(encoded_hash, password)
    except (InvalidHashError, VerificationError):
        return False


def create_access_token(user_id: int, secret: str) -> str:
    if len(secret) < 32:
        raise ValueError("JWT secret must contain at least 32 characters")
    now = datetime.now(timezone.utc)
    return jwt.encode({"sub": str(user_id), "iat": now, "exp": now + timedelta(minutes=15), "type": "access"}, secret, algorithm="HS256")


def decode_access_token(token: str, secret: str) -> int:
    if len(secret) < 32:
        raise ValueError("JWT secret must contain at least 32 characters")
    claims = jwt.decode(token, secret, algorithms=["HS256"], options={"require": ["sub", "iat", "exp", "type"]})
    if claims["type"] != "access" or not claims["sub"].isdigit() or int(claims["sub"]) < 1:
        raise jwt.InvalidTokenError("Invalid access token")
    return int(claims["sub"])
