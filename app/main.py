from flask import Blueprint,render_template,session
from .auth import login_required
from .models import User
main_bp=Blueprint("main",__name__)
@main_bp.get("/")
def index(): return render_template("index.html",logged_in=bool(session.get("user_id")))
@main_bp.get("/dashboard")
@login_required
def dashboard():
    user=User.query.get(session["user_id"])
    return render_template("dashboard.html",user=user)
