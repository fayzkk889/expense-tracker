"""Seed default categories into the database."""
import logging

from app.extensions import db
from app.models.category import Category

logger = logging.getLogger(__name__)

DEFAULT_CATEGORIES = [
    {"name": "Food", "color": "#EF4444"},
    {"name": "Transport", "color": "#3B82F6"},
    {"name": "Housing", "color": "#8B5CF6"},
    {"name": "Utilities", "color": "#F59E0B"},
    {"name": "Entertainment", "color": "#EC4899"},
    {"name": "Other", "color": "#6B7280"},
]


def seed_categories() -> None:
    """Insert default categories if the table is empty."""
    if Category.query.count() == 0:
        for cat_data in DEFAULT_CATEGORIES:
            category = Category(**cat_data)
            db.session.add(category)
        db.session.commit()
        logger.info(f"Seeded {len(DEFAULT_CATEGORIES)} default categories.")
