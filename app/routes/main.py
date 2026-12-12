"""
CONTROLLER - Discovery module (Increment 3)   Owner: Yassine
FR8 browse, FR9 keyword search, FR10 filters - all on the homepage.
"""
from flask import Blueprint, render_template, request

from app.models import ItemCondition
from app.services.search_service import SearchService

main_bp = Blueprint("main", __name__)


@main_bp.route("/")
def index():
    service = SearchService()
    listings, filtered = service.search(request.args)
    return render_template(
        "index.html",
        listings=listings,
        filtered=filtered,
        categories=service.get_categories(),
        conditions=list(ItemCondition),
        args=request.args,
    )
