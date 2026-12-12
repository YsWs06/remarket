"""
Design pattern: REPOSITORY - all SQL about listings.

search() receives a list of FilterStrategy objects (Strategy pattern) and
combines them. The repository does not know which filters exist: each
strategy brings its own SQL condition.
"""
from app.database import Database
from app.models import Listing, ListingFactory, ListingStatus
from app.repositories.photo_repository import PhotoRepository

_BASE_SELECT = """
    SELECT l.*, u.username AS seller_name, c.name AS category_name
    FROM listings l
    JOIN users u      ON u.user_id = l.seller_id
    JOIN categories c ON c.category_id = l.category_id
"""


class ListingRepository:
    def __init__(self):
        self.db = Database.get_instance()
        self.photos = PhotoRepository()

    def _load(self, rows):
        listings = [ListingFactory.from_row(r) for r in rows]   # FACTORY
        for listing in listings:
            listing.photos = self.photos.find_by_listing(listing.listing_id)
        return listings

    def find_by_id(self, listing_id):
        row = self.db.get_connection().execute(
            _BASE_SELECT + " WHERE l.listing_id = ?", (listing_id,)
        ).fetchone()
        result = self._load([row]) if row else []
        return result[0] if result else None

    def find_by_seller(self, seller_id):
        rows = self.db.get_connection().execute(
            _BASE_SELECT + " WHERE l.seller_id = ? AND l.status != 'REMOVED' "
                           "ORDER BY l.created_at DESC",
            (seller_id,),
        ).fetchall()
        return self._load(rows)

    def search(self, filters=None):
        """Browse/search available listings. `filters` = list of FilterStrategy."""
        clauses = ["l.status = ?"]
        params = [ListingStatus.AVAILABLE.name]
        for f in filters or []:
            clauses.append(f.clause())
            params.extend(f.params())
        sql = _BASE_SELECT + " WHERE " + " AND ".join(clauses) + " ORDER BY l.created_at DESC"
        rows = self.db.get_connection().execute(sql, params).fetchall()
        return self._load(rows)

    def save(self, listing: Listing) -> Listing:
        conn = self.db.get_connection()
        values = (listing.category_id, listing.title, listing.description, listing.price,
                  listing.size, listing.condition.name, listing.status.name, listing.location)
        if listing.listing_id is None:
            cur = conn.execute(
                "INSERT INTO listings (category_id, title, description, price, size, "
                "condition, status, location, seller_id) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
                values + (listing.seller_id,),
            )
            listing.listing_id = cur.lastrowid
        else:
            conn.execute(
                "UPDATE listings SET category_id = ?, title = ?, description = ?, price = ?, "
                "size = ?, condition = ?, status = ?, location = ? WHERE listing_id = ?",
                values + (listing.listing_id,),
            )
        conn.commit()
        return listing

    def delete(self, listing_id):
        conn = self.db.get_connection()
        conn.execute("DELETE FROM listings WHERE listing_id = ?", (listing_id,))
        conn.commit()
