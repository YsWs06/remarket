"""Design pattern: REPOSITORY - all SQL about categories."""
from app.database import Database
from app.models import Category


class CategoryRepository:
    def __init__(self):
        self.db = Database.get_instance()

    def find_all(self):
        rows = self.db.get_connection().execute(
            "SELECT * FROM categories ORDER BY category_id"
        ).fetchall()
        return [Category.from_row(r) for r in rows]

    def find_by_id(self, category_id):
        row = self.db.get_connection().execute(
            "SELECT * FROM categories WHERE category_id = ?", (category_id,)
        ).fetchone()
        return Category.from_row(row)

    def find_children_ids(self, category_id):
        """A parent category also matches its sub-categories (e.g. Clothing -> Women)."""
        rows = self.db.get_connection().execute(
            "SELECT category_id FROM categories WHERE parent_id = ?", (category_id,)
        ).fetchall()
        return [r["category_id"] for r in rows]
