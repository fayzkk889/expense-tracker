"""Routes package — blueprint registration."""
from flask import Flask

from app.routes.categories import categories_bp
from app.routes.expenses import expenses_bp


def register_routes(app: Flask) -> None:
    """Register all route blueprints."""
    app.register_blueprint(categories_bp, url_prefix="/api")
    app.register_blueprint(expenses_bp, url_prefix="/api")
