"""Category API endpoints."""
import logging

from flask import Blueprint, jsonify, request, abort
from marshmallow import ValidationError

from app.extensions import db
from app.models.category import Category
from app.schemas.category import CategorySchema

logger = logging.getLogger(__name__)

categories_bp = Blueprint("categories", __name__)

category_schema = CategorySchema()
categories_list_schema = CategorySchema(many=True)


@categories_bp.route("/categories", methods=["GET"])
def list_categories():
    """Return all categories."""
    categories = Category.query.order_by(Category.name).all()
    return jsonify(categories_list_schema.dump(categories)), 200


@categories_bp.route("/categories", methods=["POST"])
def create_category():
    """Create a new category."""
    json_data = request.get_json(silent=True)
    if not json_data:
        abort(400, description="Request body is required")

    try:
        data = category_schema.load(json_data)
    except ValidationError as err:
        logger.info(f"Category validation failed: {err.messages}")
        abort(400, description={
            "error": {
                "code": "VALIDATION_ERROR",
                "message": "Validation failed",
                "details": err.messages,
            }
        })

    category = Category(**data)
    db.session.add(category)
    db.session.commit()
    logger.info(f"Created category: {category.name}")
    return jsonify(category_schema.dump(category)), 201


@categories_bp.route("/categories/<int:category_id>", methods=["DELETE"])
def delete_category(category_id: int):
    """Delete a category if it has no linked expenses."""
    category = db.session.get(Category, category_id)
    if not category:
        abort(404, description="Category not found")

    if category.expenses:
        abort(409, description="Cannot delete category with existing expenses")

    db.session.delete(category)
    db.session.commit()
    logger.info(f"Deleted category: {category.name}")
    return jsonify({"message": f"Category '{category.name}' deleted"}), 200
