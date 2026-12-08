import os
from datetime import timedelta
from flask import Flask, render_template
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from flask_session import Session
from flask_sqlalchemy import SQLAlchemy
from flask_wtf.csrf import CSRFError, CSRFProtect
from sqlalchemy.orm import DeclarativeBase

class Base(DeclarativeBase): pass
db = SQLAlchemy(model_class=Base)
csrf = CSRFProtect()
server_session = Session()
limiter = Limiter(key_func=get_remote_address, default_limits=[])

def create_app(test_config=None):
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_mapping(
        SECRET_KEY=os.environ.get("SECRET_KEY"),
        SQLALCHEMY_DATABASE_URI=os.environ.get("DATABASE_URL", "sqlite:///" + os.path.join(app.instance_path, "app.sqlite")),
        SQLALCHEMY_TRACK_MODIFICATIONS=False,
        SESSION_TYPE="sqlalchemy", SESSION_PERMANENT=True, SESSION_USE_SIGNER=True,
        SESSION_SQLALCHEMY=db, SESSION_SQLALCHEMY_TABLE="server_sessions",
        SESSION_COOKIE_NAME="__Host-tryhackme_session", SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SECURE=os.environ.get("COOKIE_SECURE","true").lower()=="true",
        SESSION_COOKIE_SAMESITE="Lax", PERMANENT_SESSION_LIFETIME=timedelta(minutes=30),
        SESSION_REFRESH_EACH_REQUEST=True, MAX_CONTENT_LENGTH=16*1024,
        WTF_CSRF_TIME_LIMIT=timedelta(hours=1),
        RATELIMIT_STORAGE_URI=os.environ.get("RATELIMIT_STORAGE_URI","memory://"),
    )
    if test_config: app.config.update(test_config)
    if not app.config.get("SECRET_KEY"):
        if app.config.get("TESTING"): app.config["SECRET_KEY"]="test-only-secret-do-not-use"
        else: raise RuntimeError("Set SECRET_KEY in the environment before starting the app.")
    if app.config["SESSION_COOKIE_NAME"].startswith("__Host-") and not app.config["SESSION_COOKIE_SECURE"]:
        app.config["SESSION_COOKIE_NAME"]="tryhackme_session"
    os.makedirs(app.instance_path, exist_ok=True)
    db.init_app(app); csrf.init_app(app); server_session.init_app(app); limiter.init_app(app)
    from . import models
    from .auth import auth_bp
    from .main import main_bp
    app.register_blueprint(auth_bp); app.register_blueprint(main_bp)

    @app.after_request
    def security_headers(response):
        response.headers.setdefault("X-Content-Type-Options","nosniff")
        response.headers.setdefault("X-Frame-Options","DENY")
        response.headers.setdefault("Referrer-Policy","strict-origin-when-cross-origin")
        response.headers.setdefault("Permissions-Policy","camera=(), microphone=(), geolocation=()")
        response.headers.setdefault("Content-Security-Policy","default-src 'self'; style-src 'self'; form-action 'self'; frame-ancestors 'none'; base-uri 'self'")
        if response.mimetype=="text/html": response.headers["Cache-Control"]="no-store"
        return response

    @app.errorhandler(CSRFError)
    def handle_csrf_error(error):
        return render_template("error.html",message="Your form expired. Please try again."),400

    @app.cli.command("init-db")
    def init_db_command():
        db.create_all()
        print("Database tables created.")
    return app
