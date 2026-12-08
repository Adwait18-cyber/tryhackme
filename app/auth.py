import re
from functools import wraps
from flask import Blueprint,flash,redirect,render_template,request,session,url_for
from sqlalchemy.exc import IntegrityError
from . import db,limiter
from .models import User
from .security import hash_password,password_needs_rehash,verify_password
auth_bp=Blueprint("auth",__name__)

def login_required(view):
    @wraps(view)
    def wrapped_view(**kwargs):
        user_id=session.get("user_id")
        if not user_id or not db.session.get(User,user_id):
            session.clear(); flash("Please log in to continue.","info")
            return redirect(url_for("auth.login"))
        return view(**kwargs)
    return wrapped_view

def valid_email(email):
    return bool(re.fullmatch(r"[^\\s@]+@[^\\s@]+\\.[^\\s@]+",email))

@auth_bp.route("/register",methods=["GET","POST"])
@limiter.limit("5 per hour",methods=["POST"])
def register():
    if request.method=="POST":
        email=request.form.get("email","").strip().lower()
        password=request.form.get("password","")
        if len(email)>254 or not valid_email(email): flash("Enter a valid email address.","error")
        elif len(password)<12 or len(password)>128: flash("Use a password between 12 and 128 characters.","error")
        else:
            user=User(email=email,password_hash=hash_password(password)); db.session.add(user)
            try: db.session.commit()
            except IntegrityError:
                db.session.rollback(); flash("An account with that email may already exist.","error")
            else:
                flash("Account created. You can now log in.","success")
                return redirect(url_for("auth.login"))
    return render_template("register.html")

@auth_bp.route("/login",methods=["GET","POST"])
@limiter.limit("5 per minute",methods=["POST"])
def login():
    if request.method=="POST":
        email=request.form.get("email","").strip().lower()
        password=request.form.get("password","")
        user=db.session.scalar(db.select(User).where(User.email==email))
        if not user or not verify_password(user.password_hash,password):
            flash("Invalid email or password.","error")
        else:
            if password_needs_rehash(user.password_hash):
                user.password_hash=hash_password(password); db.session.commit()
            session.clear(); session["user_id"]=user.id; session.permanent=True
            return redirect(url_for("main.dashboard"))
    return render_template("login.html")

@auth_bp.post("/logout")
@login_required
def logout():
    session.clear(); flash("You have been logged out.","success")
    return redirect(url_for("auth.login"))
