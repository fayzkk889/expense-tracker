"""Edge case validation tests."""
import json


class TestValidationEdgeCases:
    """Test validation edge cases from the spec."""

    def test_empty_body_returns_400(self, client, init_db):
        """Should reject requests with no JSON body."""
        response = client.post(
            "/api/expenses",
            data="",
            content_type="application/json",
        )
        assert response.status_code == 400

    def test_whitespace_description_rejected(self, client, seed_category):
        """Should reject description that is only whitespace."""
        response = client.post(
            "/api/expenses",
            data=json.dumps({
                "amount": 10.00,
                "description": "   ",
                "category_id": seed_category.id,
                "date": "2025-01-15",
            }),
            content_type="application/json",
        )
        assert response.status_code == 400

    def test_negative_amount_rejected(self, client, seed_category):
        """Should reject negative amounts."""
        response = client.post(
            "/api/expenses",
            data=json.dumps({
                "amount": -5,
                "description": "Bad expense",
                "category_id": seed_category.id,
                "date": "2025-01-15",
            }),
            content_type="application/json",
        )
        assert response.status_code == 400

    def test_invalid_date_format_rejected(self, client, seed_category):
        """Should reject invalid date string."""
        response = client.post(
            "/api/expenses",
            data=json.dumps({
                "amount": 10.00,
                "description": "Test",
                "category_id": seed_category.id,
                "date": "not-a-date",
            }),
            content_type="application/json",
        )
        assert response.status_code == 400

    def test_zero_amount_rejected(self, client, seed_category):
        """Should reject zero amount."""
        response = client.post(
            "/api/expenses",
            data=json.dumps({
                "amount": 0,
                "description": "Zero expense",
                "category_id": seed_category.id,
                "date": "2025-01-15",
            }),
            content_type="application/json",
        )
        assert response.status_code == 400

    def test_over_max_amount_rejected(self, client, seed_category):
        """Should reject amount over 999999.99."""
        response = client.post(
            "/api/expenses",
            data=json.dumps({
                "amount": 1000000,
                "description": "Too much",
                "category_id": seed_category.id,
                "date": "2025-01-15",
            }),
            content_type="application/json",
        )
        assert response.status_code == 400
