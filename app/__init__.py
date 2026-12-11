"""
ReMarket - Flask application factory.

3-tier architecture inside one server:
  Presentation tier : app/templates + app/static   (HTML/CSS pages)
  Application tier  : app/routes (controllers) + app/services (business logic)
  Data tier         : app/repositories + app/database.py + SQLite file

Rule: routes -> services -> repositories -> database. No layer skips another.
"""
import os

from flask import Flask, session

from .config import Config
from .database import Database


def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    os.makedirs(os.path.dirname(app.config["DATABASE_PATH"]), exist_ok=True)
    os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)

    # Data tier: one Database instance for the whole app (Singleton)
    db = Database(app.config["DATABASE_PATH"])
    with app.app_context():
        db.init_schema()

    @app.teardown_appcontext
    def close_db(exception=None):
        Database.get_instance().close_connection()

    # Make the logged-in user available in every template
    @app.context_processor
    def inject_current_user():
        from .repositories import UserRepository
        user_id = session.get("user_id")
        user = UserRepository().find_by_id(user_id) if user_id else None
        return {"current_user": user}

    # Controllers (one blueprint per module - NFR15)
    from .routes.main import main_bp
    from .routes.auth import auth_bp
    from .routes.listings import listings_bp
    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(listings_bp)

    return app
