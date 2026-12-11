"""Listings module (Sprint/Increment 2: FR4-FR7) - Mohamed. Placeholders for now."""
from flask import Blueprint, render_template

listings_bp = Blueprint("listings", __name__, url_prefix="/listings")


def _soon(feature, owner="Mohamed"):
    return render_template("coming_soon.html", feature=feature, owner=owner)


@listings_bp.route("/new")
def create():
    return _soon("Publish a listing (FR4, FR7)")


@listings_bp.route("/mine")
def my_listings():
    return _soon("My listings - edit, delete, mark as sold (FR5, FR6)")


@listings_bp.route("/<int:listing_id>")
def detail(listing_id):
    return _soon("Listing details (FR8)", owner="Yassine")
