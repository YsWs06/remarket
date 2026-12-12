"""
Design pattern: REPOSITORY
All SQL about users lives here. Services never write SQL themselves:
they ask the repository for User objects. If the database changes
(e.g. SQLite -> PostgreSQL), only this layer changes.
"""
from app.database import Database
from app.models import User


class UserRepository:
    def __init__(self):
        self.db = Database.get_instance()

    def find_by_id(self, user_id):
        row = self.db.get_connection().execute(
            "SELECT * FROM users WHERE user_id = ?", (user_id,)
        ).fetchone()
        return User.from_row(row)

    def find_by_email(self, email):
        row = self.db.get_connection().execute(
            "SELECT * FROM users WHERE email = ?", (email.lower(),)
        ).fetchone()
        return User.from_row(row)

    def find_by_username(self, username):
        row = self.db.get_connection().execute(
            "SELECT * FROM users WHERE username = ?", (username,)
        ).fetchone()
        return User.from_row(row)

    def count(self):
        return self.db.get_connection().execute("SELECT COUNT(*) FROM users").fetchone()[0]

    def save(self, user: User) -> User:
        conn = self.db.get_connection()
        if user.user_id is None:
            cur = conn.execute(
                "INSERT INTO users (username, email, password_hash, city) VALUES (?, ?, ?, ?)",
                (user.username, user.email.lower(), user.password_hash, user.city),
            )
            user.user_id = cur.lastrowid
        else:
            conn.execute(
                "UPDATE users SET username = ?, email = ?, password_hash = ?, city = ?, "
                "is_suspended = ? WHERE user_id = ?",
                (user.username, user.email.lower(), user.password_hash, user.city,
                 int(user.is_suspended), user.user_id),
            )
        conn.commit()
        return user
