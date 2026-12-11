from flask import Blueprint, render_template

from app.repositories import CategoryRepository, ListingRepository

main_bp = Blueprint("main", __name__)


@main_bp.route("/")
def index():
    # Skeleton: show all available listings.
    # Yassine's module replaces this with SearchService (search + filters).
    listings = ListingRepository().search()
    categories = CategoryRepository().find_all()
    return render_template("index.html", listings=listings, categories=categories)
