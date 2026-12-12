"""
CONTROLLER - Listings module (Increment 2)   Owner: Mohamed
FR4 publish, FR5 edit/delete, FR6 mark as sold / available, FR7 category.
The listing details page (FR8) belongs to Yassine's Discovery module.
"""
from flask import Blueprint, abort, flash, redirect, render_template, request, session, url_for

from app.models import ItemCondition
from app.routes.decorators import login_required
from app.services.listing_service import ListingError, ListingService

listings_bp = Blueprint("listings", __name__, url_prefix="/listings")


def _form_page(template_form, listing=None, status=200):
    service = ListingService()
    return render_template(
        "listings/form.html",
        form=template_form,
        listing=listing,
        categories=service.get_categories(),
        conditions=list(ItemCondition),
    ), status


@listings_bp.route("/new", methods=["GET", "POST"])                    # FR4, FR7
@login_required
def create():
    if request.method == "POST":
        try:
            listing = ListingService().create_listing(
                session["user_id"], request.form, request.files.getlist("photos")
            )
        except ListingError as e:
            flash(str(e), "error")
            return _form_page(request.form, status=400)
        flash("Your item is now on ReMarket!", "success")
        return redirect(url_for("listings.detail", listing_id=listing.listing_id))
    return _form_page({})


@listings_bp.route("/mine")                                             # FR5, FR6
@login_required
def my_listings():
    listings = ListingService().get_seller_listings(session["user_id"])
    return render_template("listings/my_listings.html", listings=listings)


@listings_bp.route("/<int:listing_id>/edit", methods=["GET", "POST"])  # FR5
@login_required
def edit(listing_id):
    service = ListingService()
    listing = service.get_listing(listing_id)
    if listing is None:
        abort(404)
    if listing.seller_id != session["user_id"]:
        abort(403)
    if request.method == "POST":
        try:
            listing = service.update_listing(
                listing_id, session["user_id"], request.form,
                request.files.getlist("photos"), request.form.getlist("remove_photo"),
            )
        except ListingError as e:
            flash(str(e), "error")
            return _form_page(request.form, listing, status=400)
        flash("Listing updated.", "success")
        return redirect(url_for("listings.detail", listing_id=listing_id))
    form = {
        "title": listing.title, "description": listing.description, "price": listing.price,
        "size": listing.size or "", "condition": listing.condition.name,
        "category_id": str(listing.category_id), "location": listing.location or "",
    }
    return _form_page(form, listing)


@listings_bp.route("/<int:listing_id>/delete", methods=["POST"])       # FR5
@login_required
def delete(listing_id):
    try:
        ListingService().delete_listing(listing_id, session["user_id"])
        flash("Listing deleted.", "success")
    except ListingError as e:
        flash(str(e), "error")
    return redirect(url_for("listings.my_listings"))


@listings_bp.route("/<int:listing_id>/sold", methods=["POST"])         # FR6
@login_required
def mark_sold(listing_id):
    try:
        ListingService().mark_as_sold(listing_id, session["user_id"])
        flash("Marked as sold.", "success")
    except ListingError as e:
        flash(str(e), "error")
    return redirect(request.referrer or url_for("listings.my_listings"))


@listings_bp.route("/<int:listing_id>/available", methods=["POST"])    # FR6
@login_required
def mark_available(listing_id):
    try:
        ListingService().mark_as_available(listing_id, session["user_id"])
        flash("Your item is available again.", "success")
    except ListingError as e:
        flash(str(e), "error")
    return redirect(request.referrer or url_for("listings.my_listings"))


# ---- Discovery module (Increment 3) - Owner: Yassine ----
@listings_bp.route("/<int:listing_id>")                                 # FR8 view details
def detail(listing_id):
    listing = ListingService().get_listing(listing_id)
    if listing is None or listing.status.name == "REMOVED":
        abort(404)
    is_owner = session.get("user_id") == listing.seller_id
    if not listing.is_available() and not is_owner:
        flash("This item has been sold.", "info")
    return render_template("listings/detail.html", listing=listing, is_owner=is_owner)
