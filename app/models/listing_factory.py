"""
Design pattern: FACTORY

Problem: a Listing is built from two different sources:
  - a web form, when a seller publishes or edits an item (FR4, FR5), where every
    field arrives as text and must be checked and converted (price -> number,
    condition -> ItemCondition enum, category -> id...);
  - a database row, when the data tier loads listings (FR8-FR10), where the
    enums are stored as names and extra fields come from joins.
If every part of the code built Listing objects itself, these conversions would
be repeated and could become inconsistent.

Solution: ListingFactory is the single place that knows how to create a Listing.
Callers just ask for one ("from this form", "from this row") and get a ready,
valid object. To change how listings are built (e.g. a new field), only the
factory changes.
"""
from .enums import ItemCondition, ListingStatus
from .listing import Listing


class InvalidListingData(ValueError):
    """The form data cannot produce a valid Listing (message is user-readable)."""


class ListingFactory:

    # ---------- from a form (FR4 publish, FR5 edit) ----------
    @staticmethod
    def from_form(form, seller_id):
        """Create a new, valid Listing from submitted form fields."""
        return Listing(listing_id=None, seller_id=seller_id,
                       **ListingFactory.fields_from_form(form))

    @staticmethod
    def fields_from_form(form):
        """Check and convert form text into Listing attributes."""
        title = form.get("title", "").strip()
        if len(title) < 3:
            raise InvalidListingData("The title must have at least 3 characters.")
        try:
            price = round(float(form.get("price", "")), 2)
        except ValueError:
            raise InvalidListingData("Please enter a valid price.")
        if price < 0:
            raise InvalidListingData("The price cannot be negative.")
        try:
            condition = ItemCondition[form.get("condition", "")]
        except KeyError:
            raise InvalidListingData("Please choose the item's condition.")
        try:
            category_id = int(form.get("category_id", ""))
        except ValueError:
            raise InvalidListingData("Please choose a category.")
        return {
            "title": title,
            "description": form.get("description", "").strip(),
            "price": price,
            "size": form.get("size", "").strip() or None,
            "condition": condition,
            "category_id": category_id,                       # FR7
            "location": form.get("location", "").strip() or None,
        }

    # ---------- from a database row (data tier) ----------
    @staticmethod
    def from_row(row):
        """Rebuild a Listing loaded by ListingRepository."""
        if row is None:
            return None
        keys = row.keys()
        return Listing(
            listing_id=row["listing_id"],
            seller_id=row["seller_id"],
            category_id=row["category_id"],
            title=row["title"],
            description=row["description"] or "",
            price=row["price"],
            size=row["size"],
            condition=ItemCondition[row["condition"]],
            status=ListingStatus[row["status"]],
            location=row["location"],
            created_at=row["created_at"],
            seller_name=row["seller_name"] if "seller_name" in keys else None,
            category_name=row["category_name"] if "category_name" in keys else None,
        )
