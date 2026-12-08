from flask import Blueprint, g, render_template, session

from .auth import login_required


main_bp = Blueprint("main", __name__)


@main_bp.get("/")
def index():
    return render_template("index.html", logged_in=bool(session.get("user_id")))


@main_bp.get("/dashboard")
@login_required
def dashboard():
    return render_template("dashboard.html", user=g.current_user)
