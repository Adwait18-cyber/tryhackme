import re

import pytest

from app import create_app, db
from app.models import User


def register(client, email="learner@example.com", password="correct horse battery staple"):
    return client.post(
        "/register",
        data={"email": email, "password": password},
        follow_redirects=True,
    )


def login(client, email="learner@example.com", password="correct horse battery staple"):
    return client.post(
        "/login",
        data={"email": email, "password": password},
    )


def csrf_token(client):
    response = client.get("/login")
    match = re.search(rb'name="csrf_token" value="([^"]+)"', response.data)
    assert match is not None
    return match.group(1).decode()


def test_register_stores_argon2_hash(client, app):
    response = register(client)
    assert response.status_code == 200

    with app.app_context():
        user = db.session.scalar(
            db.select(User).where(User.email == "learner@example.com")
        )
        assert user is not None
        assert user.password_hash.startswith("$argon2")


def test_rejects_short_and_long_passwords(client):
    assert b"between 12 and 128" in register(client, password="short").data
    assert b"between 12 and 128" in register(
        client,
        email="long@example.com",
        password="x" * 129,
    ).data


def test_rejects_malformed_email_addresses(client):
    for email in ("not-an-email", "user @example.com", "user@example", "a@@example.com"):
        response = register(client, email=email)
        assert b"valid email address" in response.data


def test_email_is_normalized_before_storage(client, app):
    register(client, email="  Learner@Example.COM  ")
    with app.app_context():
        user = db.session.scalar(db.select(User))
        assert user.email == "learner@example.com"


def test_duplicate_email_is_handled_case_insensitively(client):
    register(client)
    response = register(client, email="LEARNER@EXAMPLE.COM")
    assert b"may already exist" in response.data


def test_login_and_protected_dashboard(client):
    register(client)
    response = login(client)
    assert response.status_code == 302
    assert response.headers["Location"].endswith("/dashboard")
    assert b"learner@example.com" in client.get("/dashboard").data


def test_login_rotates_server_side_session_identifier(client):
    register(client)
    client.post(
        "/login",
        data={"email": "learner@example.com", "password": "incorrect password"},
    )
    old_cookie = client.get_cookie("tryhackme_session")
    assert old_cookie is not None

    response = login(client)
    new_cookie = client.get_cookie("tryhackme_session")

    assert response.status_code == 302
    assert new_cookie is not None
    assert old_cookie.value != new_cookie.value


def test_invalid_password_does_not_login(client):
    register(client)
    response = login(client, password="incorrect password")
    assert response.status_code == 200
    assert b"Invalid email or password" in response.data
    assert client.get("/dashboard").status_code == 302


def test_unknown_email_uses_generic_login_error(client):
    response = login(client, email="unknown@example.com", password="incorrect password")
    assert b"Invalid email or password" in response.data


def test_logout_clears_session(client):
    register(client)
    login(client)
    response = client.post("/logout")
    assert response.status_code == 302
    assert response.headers["Location"].endswith("/login")
    assert client.get("/dashboard").status_code == 302


def test_invalid_session_user_is_cleared(client):
    with client.session_transaction() as session:
        session["user_id"] = 99999
    assert client.get("/dashboard").status_code == 302
    with client.session_transaction() as session:
        assert "user_id" not in session


def test_security_headers_and_html_cache_policy(client):
    response = client.get("/")
    assert response.headers["X-Content-Type-Options"] == "nosniff"
    assert response.headers["X-Frame-Options"] == "DENY"
    assert "default-src 'self'" in response.headers["Content-Security-Policy"]
    assert response.headers["Cross-Origin-Opener-Policy"] == "same-origin"
    assert response.headers["Cache-Control"] == "no-store"


def test_session_cookie_configuration(app):
    assert app.config["SESSION_COOKIE_HTTPONLY"] is True
    assert app.config["SESSION_COOKIE_SAMESITE"] == "Lax"
    assert app.config["SESSION_COOKIE_PATH"] == "/"
    assert app.config["SESSION_COOKIE_SECURE"] is False
    assert app.config["SESSION_COOKIE_NAME"] == "tryhackme_session"


def test_csrf_rejects_post_without_token(csrf_client):
    response = csrf_client.post(
        "/login",
        data={"email": "learner@example.com", "password": "not-a-real-password"},
    )
    assert response.status_code == 400
    assert b"form expired or was invalid" in response.data


def test_csrf_accepts_valid_token(csrf_client):
    token = csrf_token(csrf_client)
    response = csrf_client.post(
        "/login",
        data={
            "csrf_token": token,
            "email": "learner@example.com",
            "password": "not-a-real-password",
        },
    )
    assert response.status_code == 200


def test_login_rate_limit_returns_429(rate_limited_client):
    responses = [
        rate_limited_client.post(
            "/login",
            data={"email": "missing@example.com", "password": "not-a-real-password"},
        )
        for _ in range(6)
    ]
    assert responses[-1].status_code == 429
    assert b"Too many attempts" in responses[-1].data


def test_production_requires_secure_cookies(monkeypatch):
    monkeypatch.setenv("APP_ENV", "production")
    monkeypatch.setenv("SECRET_KEY", "production-test-secret")
    monkeypatch.setenv("COOKIE_SECURE", "false")
    monkeypatch.setenv("RATELIMIT_STORAGE_URI", "redis://localhost:6379/0")
    monkeypatch.setenv("DATABASE_URL", "postgresql+psycopg://user:pass@localhost/app")

    with pytest.raises(RuntimeError, match="COOKIE_SECURE=true"):
        create_app()


def test_production_requires_shared_rate_limit_storage(monkeypatch):
    monkeypatch.setenv("APP_ENV", "production")
    monkeypatch.setenv("SECRET_KEY", "production-test-secret")
    monkeypatch.setenv("COOKIE_SECURE", "true")
    monkeypatch.setenv("RATELIMIT_STORAGE_URI", "memory://")
    monkeypatch.setenv("DATABASE_URL", "postgresql+psycopg://user:pass@localhost/app")

    with pytest.raises(RuntimeError, match="shared rate-limit storage"):
        create_app()


def test_production_rejects_sqlite(monkeypatch):
    monkeypatch.setenv("APP_ENV", "production")
    monkeypatch.setenv("SECRET_KEY", "production-test-secret")
    monkeypatch.setenv("COOKIE_SECURE", "true")
    monkeypatch.setenv("RATELIMIT_STORAGE_URI", "redis://localhost:6379/0")
    monkeypatch.setenv("DATABASE_URL", "sqlite:///production.sqlite")
    monkeypatch.setenv("TRUSTED_HOSTS", "auth.example.test")

    with pytest.raises(RuntimeError, match="managed database"):
        create_app()


def test_production_requires_trusted_hosts(monkeypatch):
    monkeypatch.setenv("APP_ENV", "production")
    monkeypatch.setenv("SECRET_KEY", "production-test-secret")
    monkeypatch.setenv("COOKIE_SECURE", "true")
    monkeypatch.setenv("RATELIMIT_STORAGE_URI", "redis://localhost:6379/0")
    monkeypatch.setenv("DATABASE_URL", "postgresql+psycopg://user:pass@localhost/app")
    monkeypatch.delenv("TRUSTED_HOSTS", raising=False)

    with pytest.raises(RuntimeError, match="TRUSTED_HOSTS"):
        create_app()
