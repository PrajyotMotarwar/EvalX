from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from app.auth import database_session, jwt_secret
from app.main import app
from app.models import Base


def test_registration_login_refresh_rotation_and_logout():
    engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    Base.metadata.create_all(engine)

    def session_override():
        with Session(engine) as session:
            yield session

    app.dependency_overrides[database_session] = session_override
    app.dependency_overrides[jwt_secret] = lambda: "s" * 32
    try:
        client = TestClient(app)
        credentials = {"email": "User@example.com", "password": "a long secure password"}
        registered = client.post("/api/v1/auth/register", json=credentials)
        assert registered.status_code == 201
        tokens = registered.json()
        assert client.get("/api/v1/auth/me", headers={"Authorization": "Bearer " + tokens["access_token"]}).json()["email"] == "user@example.com"
        assert client.post("/api/v1/auth/register", json=credentials).status_code == 409
        assert client.post("/api/v1/auth/login", json={**credentials, "password": "wrong password long"}).status_code == 401
        rotated = client.post("/api/v1/auth/refresh", json={"refresh_token": tokens["refresh_token"]})
        assert rotated.status_code == 200
        assert client.post("/api/v1/auth/refresh", json={"refresh_token": tokens["refresh_token"]}).status_code == 401
        new_token = rotated.json()["refresh_token"]
        assert client.post("/api/v1/auth/logout", json={"refresh_token": new_token}).status_code == 204
        assert client.post("/api/v1/auth/refresh", json={"refresh_token": new_token}).status_code == 401
    finally:
        app.dependency_overrides.clear()
        engine.dispose()
