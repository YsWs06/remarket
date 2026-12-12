"""
APPLICATION TIER - Listings module (Increment 2)   Owner: Mohamed
FR4 publish a listing, FR5 edit/delete own listings, FR6 mark as sold / available,
FR7 assign a category.

Uses the REPOSITORY pattern: data access only through ListingRepository,
PhotoRepository and CategoryRepository. No SQL here.
"""
import os
import uuid

from flask import current_app
from werkzeug.utils import secure_filename

from app.models import ItemCondition, Listing, ListingStatus, Photo
from app.repositories import CategoryRepository, ListingRepository, PhotoRepository


class ListingError(Exception):
    """Raised with a message the user can read."""


class ListingService:
    def __init__(self):
        self.listings = ListingRepository()
        self.photos = PhotoRepository()
        self.categories = CategoryRepository()

    # ---------- reading ----------
    def get_listing(self, listing_id):
        return self.listings.find_by_id(listing_id)

    def get_seller_listings(self, seller_id):
        return self.listings.find_by_seller(seller_id)

    def get_categories(self):
        return self.categories.find_all()

    # ---------- FR4 + FR7: publish ----------
    def create_listing(self, seller_id, form, files):
        data = self._validate(form)
        uploads = [f for f in files if f and f.filename]
        if not uploads:
            raise ListingError("Please add at least one photo.")
        for f in uploads:
            self._check_extension(f.filename)

        listing = Listing(listing_id=None, seller_id=seller_id, **data)
        self.listings.save(listing)
        for f in uploads:                                  # S1: loop upload photos
            listing.add_photo(self._store_photo(listing.listing_id, f))
        return listing

    # ---------- FR5: edit ----------
    def update_listing(self, listing_id, user_id, form, files, remove_photo_ids=()):
        listing = self._get_own_listing(listing_id, user_id)
        data = self._validate(form)
        uploads = [f for f in files if f and f.filename]
        for f in uploads:
            self._check_extension(f.filename)

        remove_ids = {int(i) for i in remove_photo_ids}
        remaining = [p for p in listing.photos if p.photo_id not in remove_ids]
        if not remaining and not uploads:
            raise ListingError("A listing needs at least one photo.")

        for key, value in data.items():
            setattr(listing, key, value)
        self.listings.save(listing)

        for photo in listing.photos:
            if photo.photo_id in remove_ids:
                self._delete_photo_file(photo.url)
                self.photos.delete(photo.photo_id)
        for f in uploads:
            self._store_photo(listing.listing_id, f)
        return self.listings.find_by_id(listing.listing_id)

    # ---------- FR5: delete ----------
    def delete_listing(self, listing_id, user_id):
        listing = self._get_own_listing(listing_id, user_id)
        for photo in listing.photos:
            self._delete_photo_file(photo.url)
        self.listings.delete(listing.listing_id)            # photos removed by cascade

    # ---------- FR6: sold / available again ----------
    def mark_as_sold(self, listing_id, user_id):
        listing = self._get_own_listing(listing_id, user_id)
        listing.mark_as_sold()
        return self.listings.save(listing)

    def mark_as_available(self, listing_id, user_id):
        listing = self._get_own_listing(listing_id, user_id)
        listing.status = ListingStatus.AVAILABLE
        return self.listings.save(listing)

    # ---------- helpers ----------
    def _get_own_listing(self, listing_id, user_id):
        listing = self.listings.find_by_id(listing_id)
        if listing is None:
            raise ListingError("This listing does not exist.")
        if listing.seller_id != user_id:               # only the owner may change it
            raise ListingError("You can only change your own listings.")
        return listing

    def _validate(self, form):
        title = form.get("title", "").strip()
        if len(title) < 3:
            raise ListingError("The title must have at least 3 characters.")
        try:
            price = round(float(form.get("price", "")), 2)
        except ValueError:
            raise ListingError("Please enter a valid price.")
        if price < 0:
            raise ListingError("The price cannot be negative.")
        try:
            condition = ItemCondition[form.get("condition", "")]
        except KeyError:
            raise ListingError("Please choose the item's condition.")
        try:
            category = self.categories.find_by_id(int(form.get("category_id", "")))
        except ValueError:
            category = None
        if category is None:                                # FR7
            raise ListingError("Please choose a category.")
        return {
            "title": title,
            "description": form.get("description", "").strip(),
            "price": price,
            "size": form.get("size", "").strip() or None,
            "condition": condition,
            "category_id": category.category_id,
            "location": form.get("location", "").strip() or None,
        }

    @staticmethod
    def _check_extension(filename):
        ext = filename.rsplit(".", 1)[-1].lower() if "." in filename else ""
        if ext not in current_app.config["ALLOWED_PHOTO_EXTENSIONS"]:
            raise ListingError("Photos must be PNG, JPG or WEBP images.")

    def _store_photo(self, listing_id, file_storage):
        ext = secure_filename(file_storage.filename).rsplit(".", 1)[-1].lower()
        name = f"{uuid.uuid4().hex}.{ext}"
        file_storage.save(os.path.join(current_app.config["UPLOAD_FOLDER"], name))
        return self.photos.save(Photo(None, listing_id, f"/static/uploads/{name}"))

    @staticmethod
    def _delete_photo_file(url):
        if url.startswith("/static/uploads/"):
            path = os.path.join(current_app.config["UPLOAD_FOLDER"], os.path.basename(url))
            if os.path.exists(path):
                os.remove(path)
