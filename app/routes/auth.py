"""
CONTROLLER - Accounts module (Increment 1)   Owner: Yassine
FR1 register / log in, FR2 profile, FR3 log out.
"""
from flask import Blueprint, flash, redirect, render_template, request, session, url_for

from app.routes.decorators import login_required
from app.services.auth_service import AuthError, AuthService

auth_bp = Blueprint("auth", __name__, url_prefix="/auth")


@auth_bp.route("/register", methods=["GET", "POST"])        # FR1
def register():
    if request.method == "POST":
        try:
            user = AuthService().register(
                request.form.get("username", ""),
                request.form.get("email", ""),
                request.form.get("password", ""),
                request.form.get("city", ""),
            )
        except AuthError as e:
            flash(str(e), "error")
            return render_template("auth/register.html", form=request.form)
        session.clear()
        session["user_id"] = user.user_id
        flash(f"Welcome to ReMarket, {user.username}!", "success")
        return redirect(url_for("main.index"))
    return render_template("auth/register.html", form={})


@auth_bp.route("/login", methods=["GET", "POST"])           # FR1
def login():
    if request.method == "POST":
        try:
            user = AuthService().authenticate(
                request.form.get("email", ""), request.form.get("password", "")
            )
        except AuthError as e:
            flash(str(e), "error")
            return render_template("auth/login.html", form=request.form)
        session.clear()
        session["user_id"] = user.user_id
        flash(f"Hello again, {user.username}!", "success")
        next_url = request.args.get("next", "")
        return redirect(next_url if next_url.startswith("/") else url_for("main.index"))
    return render_template("auth/login.html", form={})


@auth_bp.route("/logout")                                   # FR3
def logout():
    session.clear()
    flash("You are logged out.", "info")
    return redirect(url_for("main.index"))


@auth_bp.route("/profile", methods=["GET", "POST"])         # FR2
@login_required
def profile():
    service = AuthService()
    user = service.get_user(session["user_id"])
    if request.method == "POST":
        try:
            user = service.update_profile(
                user.user_id,
                request.form.get("username", ""),
                request.form.get("email", ""),
                request.form.get("city", ""),
                request.form.get("current_password", ""),
                request.form.get("new_password", ""),
            )
            flash("Profile updated.", "success")
            return redirect(url_for("auth.profile"))
        except AuthError as e:
            flash(str(e), "error")
    return render_template("auth/profile.html", user=user)
