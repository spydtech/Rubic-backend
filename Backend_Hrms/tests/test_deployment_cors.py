from fastapi.testclient import TestClient

from app.core.config import Settings, settings
from app.main import create_app


def test_default_origins_allow_web_and_android_preflight(monkeypatch):
    monkeypatch.delenv("CORS_ORIGINS", raising=False)
    defaults = Settings(
        _env_file=None,
        SECRET_KEY="test-secret",
        MYSQL_PASSWORD="test-password",
        SUPER_ADMIN_PASSWORD="test-password",
    )
    monkeypatch.setattr(settings, "CORS_ORIGINS", defaults.CORS_ORIGINS)
    client = TestClient(create_app())

    for origin in ("https://www.rubichr.com", "https://localhost"):
        response = client.options(
            "/api/v1/health",
            headers={
                "Origin": origin,
                "Access-Control-Request-Method": "GET",
                "Access-Control-Request-Headers": "authorization",
            },
        )
        assert response.status_code == 200
        assert response.headers["access-control-allow-origin"] == origin

    response = client.options(
        "/api/v1/health",
        headers={
            "Origin": "https://untrusted.example",
            "Access-Control-Request-Method": "GET",
        },
    )
    assert response.status_code == 400
