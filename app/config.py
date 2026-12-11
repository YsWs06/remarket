import os

BASE_DIR = os.path.abspath(os.path.dirname(os.path.dirname(__file__)))


class Config:
    SECRET_KEY = os.environ.get("REMARKET_SECRET", "dev-secret-change-me")
    DATABASE_PATH = os.path.join(BASE_DIR, "database", "remarket.db")
    UPLOAD_FOLDER = os.path.join(BASE_DIR, "app", "static", "uploads")
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024        # 16 MB per request
    ALLOWED_PHOTO_EXTENSIONS = {"png", "jpg", "jpeg", "webp"}
