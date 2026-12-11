"""Design pattern: REPOSITORY - all SQL about photos."""
from app.database import Database
from app.models import Photo


class PhotoRepository:
    def __init__(self):
        self.db = Database.get_instance()

    def find_by_listing(self, listing_id):
        rows = self.db.get_connection().execute(
            "SELECT * FROM photos WHERE listing_id = ? ORDER BY photo_id", (listing_id,)
        ).fetchall()
        return [Photo.from_row(r) for r in rows]

    def save(self, photo: Photo) -> Photo:
        conn = self.db.get_connection()
        cur = conn.execute(
            "INSERT INTO photos (listing_id, url) VALUES (?, ?)", (photo.listing_id, photo.url)
        )
        conn.commit()
        photo.photo_id = cur.lastrowid
        return photo

    def delete(self, photo_id):
        conn = self.db.get_connection()
        conn.execute("DELETE FROM photos WHERE photo_id = ?", (photo_id,))
        conn.commit()
