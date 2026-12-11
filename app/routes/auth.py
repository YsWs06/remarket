"""Accounts module (Sprint/Increment 1: FR1-FR3) - Yassine. Placeholders for now."""
from flask import Blueprint, render_template

auth_bp = Blueprint("auth", __name__, url_prefix="/auth")


def _soon(feature):
    return render_template("coming_soon.html", feature=feature, owner="Yassine")


@auth_bp.route("/register")
def register():
    return _soon("Register (FR1)")


@auth_bp.route("/login")
def login():
    return _soon("Log in (FR1)")


@auth_bp.route("/logout")
def logout():
    return _soon("Log out (FR3)")


@auth_bp.route("/profile")
def profile():
    return _soon("Profile (FR2)")
