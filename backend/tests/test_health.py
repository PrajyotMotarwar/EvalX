from unittest.mock import MagicMock, patch

from fastapi import Response
from fastapi.testclient import TestClient
import pytest

from app.main import app, health


def test_health_reports_success_and_failure(monkeypatch):
    monkeypatch.setenv("DATABASE_URL", "postgresql://example")
    monkeypatch.setenv("REDIS_URL", "redis://example")
    with patch("app.main.psycopg.connect") as connect, patch("app.main.Redis.from_url") as redis:
        connect.return_value.__enter__.return_value = MagicMock()
        response = Response()
        assert health(response)["status"] == "ok"
        redis.side_effect = ConnectionError()
        response = Response()
        assert health(response)["status"] == "unavailable"
        assert response.status_code == 503


def test_startup_rejects_missing_configuration(monkeypatch):
    monkeypatch.delenv("DATABASE_URL", raising=False)
    monkeypatch.delenv("REDIS_URL", raising=False)
    with pytest.raises(RuntimeError, match="DATABASE_URL, REDIS_URL"):
        with TestClient(app):
            pass
