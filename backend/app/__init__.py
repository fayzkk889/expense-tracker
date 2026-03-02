"""Flask application factory."""
import logging
import time

from flask import Flask, jsonify, request
from flask_cors import CORS

from app.config import config_by_name
from app.extensions import db, ma
from app.errors import register_error_handlers
from app.routes import register_routes
from app.seed import seed_categories

logger = logging.getLogger(__name__)


def create_app(config_name: str = "development") -> Flask:
    """Create and configure the Flask application."""
    app = Flask(__name__)
    app.config.from_object(config_by_name[config_name])

    # Initialize extensions
    db.init_app(app)
    ma.init_app(app)
    CORS(app)

    # Set up logging
    _configure_logging(app)

    # Register error handlers and routes
    register_error_handlers(app)
    register_routes(app)

    # Health check
    _register_health_check(app)

    # Request logging
    _register_request_logging(app)

    # Create tables and seed data
    with app.app_context():
        db.create_all()
        if not app.config.get("TESTING"):
            seed_categories()

    return app


def _configure_logging(app: Flask) -> None:
    """Set up application logging."""
    log_format = "[%(asctime)s] %(levelname)s in %(module)s: %(message)s"
    logging.basicConfig(level=logging.DEBUG if app.debug else logging.INFO, format=log_format)


def _register_health_check(app: Flask) -> None:
    """Register the health check endpoint."""

    @app.route("/api/health")
    def health_check():
        """Return application health status."""
        try:
            db.session.execute(db.text("SELECT 1"))
            return jsonify({"status": "healthy", "database": "connected"}), 200
        except Exception:
            return jsonify({"status": "unhealthy", "database": "disconnected"}), 503


def _register_request_logging(app: Flask) -> None:
    """Log incoming requests with method, path, status, and duration."""

    @app.before_request
    def start_timer():
        """Record request start time."""
        request._start_time = time.time()

    @app.after_request
    def log_request(response):
        """Log completed request details."""
        duration = time.time() - getattr(request, "_start_time", time.time())
        logger.info(
            f"{request.method} {request.path} → {response.status_code} "
            f"({duration:.3f}s)"
        )
        return response
