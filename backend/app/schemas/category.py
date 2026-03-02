"""Category serialization and validation schema."""
import re

from marshmallow import fields, validate, validates, ValidationError, post_load

from app.extensions import ma
from app.models.category import Category


class CategorySchema(ma.SQLAlchemyAutoSchema):
    """Schema for Category model with validation."""

    class Meta:
        """Schema metadata."""

        model = Category
        load_instance = False
        include_fk = True

    id = fields.Integer(dump_only=True)
    name = fields.String(
        required=True,
        validate=validate.Length(min=1, max=50),
    )
    color = fields.String(
        load_default="#6B7280",
        validate=validate.Regexp(
            r"^#[0-9A-Fa-f]{6}$", error="Must be a valid hex color (e.g. #FF5733)"
        ),
    )
    created_at = fields.DateTime(dump_only=True)

    @post_load
    def strip_name(self, data: dict, **kwargs) -> dict:
        """Strip whitespace from the name field."""
        if "name" in data:
            data["name"] = data["name"].strip()
            if not data["name"]:
                raise ValidationError("Category name cannot be blank.", field_name="name")
        return data

    @validates("name")
    def validate_unique_name(self, value: str) -> None:
        """Ensure category name is unique."""
        existing = Category.query.filter_by(name=value.strip()).first()
        if existing:
            raise ValidationError("Category name already exists.")
