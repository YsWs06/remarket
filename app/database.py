"""
DATA TIER - database connection manager.

Design pattern: SINGLETON
Problem: every repository needs to talk to the same SQLite database. If each one
created its own connection settings, we would duplicate configuration and risk
inconsistent access.
Solution: one single Database object for the whole application. It knows where
the database file is, creates the tables, and hands out connections.
(SQLite connections cannot be shared between threads, so the singleton keeps one
connection per thread.)
"""
import os
import sqlite3
import threading


class Database:
    _instance = None              # the one and only instance
    _lock = threading.Lock()      # makes creation thread-safe

    def __new__(cls, db_path=None):
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    instance = super().__new__(cls)
                    instance._db_path = db_path
                    instance._local = threading.local()
                    cls._instance = instance
        return cls._instance

    @classmethod
    def get_instance(cls):
        if cls._instance is None:
            raise RuntimeError("Database not initialised. Call Database(path) first.")
        return cls._instance

    def get_connection(self):
        conn = getattr(self._local, "conn", None)
        if conn is None:
            conn = sqlite3.connect(self._db_path)
            conn.row_factory = sqlite3.Row          # rows behave like dicts
            conn.execute("PRAGMA foreign_keys = ON")
            self._local.conn = conn
        return conn

    def close_connection(self):
        conn = getattr(self._local, "conn", None)
        if conn is not None:
            conn.close()
            self._local.conn = None

    def init_schema(self):
        """Create the tables (if missing) and the default categories."""
        schema_file = os.path.join(os.path.dirname(__file__), "schema.sql")
        with open(schema_file, encoding="utf-8") as f:
            self.get_connection().executescript(f.read())
        self._seed_categories()

    def _seed_categories(self):
        conn = self.get_connection()
        if conn.execute("SELECT COUNT(*) FROM categories").fetchone()[0] > 0:
            return
        # Clothing first (project scope), other categories ready for expansion (NFR14)
        tree = {
            "Clothing": ["Women", "Men", "Kids"],
            "Shoes": [],
            "Accessories": [],
            "Furniture": [],
            "Other": [],
        }
        for parent, children in tree.items():
            cur = conn.execute("INSERT INTO categories (name) VALUES (?)", (parent,))
            for child in children:
                conn.execute(
                    "INSERT INTO categories (name, parent_id) VALUES (?, ?)",
                    (f"{parent} - {child}", cur.lastrowid),
                )
        conn.commit()
