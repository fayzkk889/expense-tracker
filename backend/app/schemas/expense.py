"""Expense serialization and validation schema."""
from datetime import date

from marshmallow import fields, validate, validates, ValidationError, post_load

from app.extensions import ma, db
from app.models.expense import Expense
from app.models.category import Category


class ExpenseSchema(ma.SQLAlchemyAutoSchema):
    """Schema for Expense model with validation."""

    class Meta:
        """Schema metadata."""

        model = Expense
        load_instance = False
        include_fk = True

    id = fields.Integer(dump_only=True)
    amount = fields.Float(
        required=True,
        validate=validate.Range(
            min=0.01,
            max=999999.99,
            min_inclusive=True,
            max_inclusive=True,
        ),
    )
    description = fields.String(
        required=True,
        validate=validate.Length(min=1, max=200),
    )
    category_id = fields.Integer(required=True)
    date = fields.Date(required=True, format="%Y-%m-%d")
    created_at = fields.DateTime(dump_only=True)
    updated_at = fields.DateTime(dump_only=True)

    # Nested category info for serialization
    category = fields.Nested(
        "CategorySchema", dump_only=True, only=("id", "name", "color")
    )

    @post_load
    def strip_description(self, data: dict, **kwargs) -> dict:
        """Strip whitespace from description."""
        if "description" in data:
            data["description"] = data["description"].strip()
            if not data["description"]:
                raise ValidationError(
                    "Description cannot be blank.", field_name="description"
                )
        return data

    @validates("date")
    def validate_not_future(self, value: date) -> None:
        """Ensure date is not in the future."""
        if value > date.today():
            raise ValidationError("Date cannot be in the future.")

    @validates("category_id")
    def validate_category_exists(self, value: int) -> None:
        """Ensure the referenced category exists."""
        if not db.session.get(Category, value):
            raise ValidationError("Category does not exist.")
