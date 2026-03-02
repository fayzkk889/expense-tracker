"""Category model."""
from datetime import datetime, timezone

from app.extensions import db


class Category(db.Model):
    """Represents an expense category."""

    __tablename__ = "categories"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    name = db.Column(db.String(50), nullable=False, unique=True)
    color = db.Column(db.String(7), nullable=False, default="#6B7280")
    created_at = db.Column(
        db.DateTime, nullable=False, default=lambda: datetime.now(timezone.utc)
    )

    expenses = db.relationship(
        "Expense", backref="category", lazy=True, passive_deletes=True
    )

    def __repr__(self) -> str:
        """Return string representation."""
        return f"<Category {self.name}>"
