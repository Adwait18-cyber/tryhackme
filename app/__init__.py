import os
from datetime import timedelta
from uuid import uuid4

from flask import Flask, render_template, request
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from flask_session import Session
from flask_sqlalchemy import SQLAlchemy
from flask_wtf.csrf import CSRFError, CSRFProtect
from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    pass


db = SQLAlchemy(model_class=Base)
csrf = CSRFProtect()
server_session = Session()
limiter = Limiter(key_func=get_remote_address, default_limits=[])


def create_app(test_config=None):
    app = Flask(__name__, instance_relative_config=True)
    database_url = os.environ.get(
        "DATABASE_URL",
        "sqlite:///" + os.path.join(app.instance_path, "app.sqlite"),
    )
    trusted_hosts = [
        host.strip()
        for host in os.environ.get("TRUSTED_HOSTS", "").split(",")
        if host.strip()
    ]

    app.config.from_mapping(
        SECRET_KEY=os.environ.get("SECRET_KEY"),
        SQLALCHEMY_DATABASE_URI=database_url,
        SQLALCHEMY_TRACK_MODIFICATIONS=False,
        SESSION_TYPE="sqlalchemy",
        SESSION_PERMANENT=True,
        SESSION_SQLALCHEMY=db,
        SESSION_SQLALCHEMY_TABLE="server_sessions",
        SESSION_COOKIE_NAME="__Host-tryhackme_session",
        SESSION_COOKIE_PATH="/",
        SESSION_COOKIE_DOMAIN=None,
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SECURE=os.environ.get("COOKIE_SECURE", "true").lower() == "true",
        SESSION_COOKIE_SAMESITE="Lax",
        PERMANENT_SESSION_LIFETIME=timedelta(minutes=30),
        SESSION_REFRESH_EACH_REQUEST=False,
        MAX_CONTENT_LENGTH=16 * 1024,
        # Flask-WTF forwards this to ItsDangerous as max_age, which expects
        # an integer number of seconds rather than a timedelta instance.
        WTF_CSRF_TIME_LIMIT=3600,
        WTF_CSRF_SSL_STRICT=True,
        RATELIMIT_STORAGE_URI=os.environ.get("RATELIMIT_STORAGE_URI", "memory://"),
        RATELIMIT_HEADERS_ENABLED=True,
        TRUSTED_HOSTS=trusted_hosts or None,
    )

    if test_config:
        app.config.update(test_config)

    # Flask-Session registers its SQLAlchemy table in shared metadata. Give each
    # isolated test app a unique table name so multiple app fixtures can coexist.
    if app.config.get("TESTING"):
        app.config["SESSION_SQLALCHEMY_TABLE"] = f"server_sessions_test_{uuid4().hex}"

    if not app.config.get("SECRET_KEY"):
        if app.config.get("TESTING"):
            app.config["SECRET_KEY"] = "test-only-secret-do-not-use"
        else:
            raise RuntimeError("Set SECRET_KEY in the environment before starting the app.")

    # The __Host- cookie prefix requires Secure and Path=/, and forbids Domain.
    # Use a non-prefixed name for local HTTP development only.
    if not app.config["SESSION_COOKIE_SECURE"]:
        app.config["SESSION_COOKIE_NAME"] = "tryhackme_session"

    if os.environ.get("APP_ENV", "development").lower() == "production":
        if not app.config["SESSION_COOKIE_SECURE"]:
            raise RuntimeError("Production requires COOKIE_SECURE=true and HTTPS.")
        if app.config["RATELIMIT_STORAGE_URI"].startswith("memory://"):
            raise RuntimeError("Production requires shared rate-limit storage such as Redis.")
        if app.config["SQLALCHEMY_DATABASE_URI"].startswith("sqlite:"):
            raise RuntimeError("Production requires a managed database such as PostgreSQL.")
        if not app.config.get("TRUSTED_HOSTS"):
            raise RuntimeError("Production requires TRUSTED_HOSTS to be configured.")

    os.makedirs(app.instance_path, exist_ok=True)
    db.init_app(app)
    csrf.init_app(app)
    server_session.init_app(app)
    limiter.init_app(app)

    from . import models  # noqa: F401
    from .auth import auth_bp
    from .main import main_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(main_bp)

    @app.after_request
    def add_security_headers(response):
        response.headers.setdefault("X-Content-Type-Options", "nosniff")
        response.headers.setdefault("X-Frame-Options", "DENY")
        response.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
        response.headers.setdefault(
            "Permissions-Policy",
            "camera=(), microphone=(), geolocation=()",
        )
        response.headers.setdefault(
            "Content-Security-Policy",
            "default-src 'self'; style-src 'self'; form-action 'self'; "
            "frame-ancestors 'none'; base-uri 'self'",
        )
        response.headers.setdefault("Cross-Origin-Opener-Policy", "same-origin")

        if request.is_secure and app.config["SESSION_COOKIE_SECURE"]:
            response.headers.setdefault("Strict-Transport-Security", "max-age=31536000")

        if response.mimetype == "text/html":
            response.headers["Cache-Control"] = "no-store"

        return response

    @app.errorhandler(CSRFError)
    def handle_csrf_error(error):
        return (
            render_template(
                "error.html",
                message="Your form expired or was invalid. Please reload the page and try again.",
            ),
            400,
        )

    @app.errorhandler(413)
    def handle_request_too_large(error):
        return render_template(
            "error.html",
            message="The submitted request is too large.",
        ), 413

    @app.errorhandler(429)
    def handle_rate_limit(error):
        return render_template(
            "error.html",
            message="Too many attempts. Please wait before trying again.",
        ), 429

    @app.cli.command("init-db")
    def init_db_command():
        """Create the database tables for a new local installation."""
        db.create_all()
        print("Database tables created.")

    return app
