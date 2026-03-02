"""Centralized error handlers — all errors return JSON."""
import logging
import traceback

from flask import jsonify, Flask
from werkzeug.exceptions import HTTPException

logger = logging.getLogger(__name__)


def register_error_handlers(app: Flask) -> None:
    """Register JSON error handlers for common HTTP errors."""

    @app.errorhandler(400)
    def bad_request(error):
        """Handle 400 Bad Request."""
        response = error.description if isinstance(error.description, dict) else {
            "error": {
                "code": "VALIDATION_ERROR",
                "message": str(error.description),
                "details": {},
            }
        }
        return jsonify(response), 400

    @app.errorhandler(404)
    def not_found(error):
        """Handle 404 Not Found."""
        return jsonify({
            "error": {
                "code": "NOT_FOUND",
                "message": str(error.description) if error.description != "" else "Resource not found",
                "details": {},
            }
        }), 404

    @app.errorhandler(409)
    def conflict(error):
        """Handle 409 Conflict."""
        return jsonify({
            "error": {
                "code": "CONFLICT",
                "message": str(error.description),
                "details": {},
            }
        }), 409

    @app.errorhandler(413)
    def request_entity_too_large(error):
        """Handle 413 Request Entity Too Large."""
        return jsonify({
            "error": {
                "code": "VALIDATION_ERROR",
                "message": "Request body too large. Maximum size is 1 MB.",
                "details": {},
            }
        }), 413

    @app.errorhandler(500)
    def internal_error(error):
        """Handle 500 Internal Server Error."""
        logger.error(f"Internal server error: {error}")
        return jsonify({
            "error": {
                "code": "INTERNAL_ERROR",
                "message": "Something went wrong. Please try again.",
                "details": {},
            }
        }), 500

    @app.errorhandler(Exception)
    def unhandled_exception(error):
        """Handle uncaught exceptions."""
        logger.error(f"Unhandled exception: {error}\n{traceback.format_exc()}")
        return jsonify({
            "error": {
                "code": "INTERNAL_ERROR",
                "message": "Something went wrong. Please try again.",
                "details": {},
            }
        }), 500
