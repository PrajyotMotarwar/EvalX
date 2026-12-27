"""Identity endpoints. Refresh tokens are stored only as digests."""

import os
import secrets
from datetime import datetime, timedelta, timezone

import jwt
from fastapi import APIRouter, Depends, Header, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import create_engine, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models import RefreshSession, User
from app.security import create_access_token, decode_access_token, hash_password, new_refresh_token, refresh_token_digest, verify_password

router = APIRouter(prefix="/api/v1/auth", tags=["authentication"])


def database_session():
    url = os.environ["DATABASE_URL"].replace("postgresql://", "postgresql+psycopg://", 1)
    engine = create_engine(url, pool_pre_ping=True)
    try:
        with Session(engine) as session:
            yield session
    finally:
        engine.dispose()


def jwt_secret():
    secret = os.environ.get("JWT_SECRET_KEY", "")
    if len(secret) < 32:
        raise HTTPException(503, "Authentication is not configured")
    return secret


class Credentials(BaseModel):
    email: str = Field(min_length=3, max_length=320, pattern=r"^[^\s@]+@[^\s@]+\.[^\s@]+$")
    password: str = Field(min_length=12, max_length=256)


class RefreshRequest(BaseModel):
    refresh_token: str = Field(min_length=32, max_length=128)


def issue_tokens(session: Session, user_id: int, secret: str) -> dict:
    refresh, digest = new_refresh_token()
    session.add(RefreshSession(id=secrets.token_hex(16), user_id=user_id, token_hash=digest, expires_at=datetime.now(timezone.utc) + timedelta(days=7)))
    return {"access_token": create_access_token(user_id, secret), "refresh_token": refresh, "token_type": "bearer"}


@router.post("/register", status_code=201)
def register(data: Credentials, session: Session = Depends(database_session), secret: str = Depends(jwt_secret)):
    user = User(email=data.email.strip().casefold(), password_hash=hash_password(data.password), role="user")
    session.add(user)
    try:
        session.flush()
        tokens = issue_tokens(session, user.id, secret)
        session.commit()
    except IntegrityError:
        session.rollback()
        raise HTTPException(409, "Account already exists")
    return tokens


@router.post("/login")
def login(data: Credentials, session: Session = Depends(database_session), secret: str = Depends(jwt_secret)):
    user = session.scalar(select(User).where(User.email == data.email.strip().casefold()))
    if not user or not verify_password(data.password, user.password_hash):
        raise HTTPException(401, "Invalid credentials")
    tokens = issue_tokens(session, user.id, secret)
    session.commit()
    return tokens


@router.post("/refresh")
def refresh(data: RefreshRequest, session: Session = Depends(database_session), secret: str = Depends(jwt_secret)):
    existing = session.scalar(select(RefreshSession).where(RefreshSession.token_hash == refresh_token_digest(data.refresh_token)).with_for_update())
    now = datetime.now(timezone.utc)
    if not existing or existing.revoked_at is not None or existing.expires_at.replace(tzinfo=timezone.utc) <= now:
        raise HTTPException(401, "Invalid refresh token")
    existing.revoked_at = now
    tokens = issue_tokens(session, existing.user_id, secret)
    session.commit()
    return tokens


@router.post("/logout", status_code=204)
def logout(data: RefreshRequest, session: Session = Depends(database_session)):
    existing = session.scalar(select(RefreshSession).where(RefreshSession.token_hash == refresh_token_digest(data.refresh_token)).with_for_update())
    if existing and existing.revoked_at is None:
        existing.revoked_at = datetime.now(timezone.utc)
        session.commit()


@router.get("/me")
def me(authorization: str = Header(default=""), session: Session = Depends(database_session), secret: str = Depends(jwt_secret)):
    if not authorization.startswith("Bearer "):
        raise HTTPException(401, "Authentication required")
    try:
        user_id = decode_access_token(authorization[7:], secret)
    except (jwt.InvalidTokenError, ValueError):
        raise HTTPException(401, "Invalid access token")
    user = session.get(User, user_id)
    if not user:
        raise HTTPException(401, "Invalid access token")
    return {"id": user.id, "email": user.email, "role": user.role}
