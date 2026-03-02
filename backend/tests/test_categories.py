"""Tests for category API endpoints."""
import json


class TestListCategories:
    """Tests for GET /api/categories."""

    def test_list_categories(self, client, seed_category):
        """Should return all categories."""
        response = client.get("/api/categories")
        assert response.status_code == 200
        data = response.get_json()
        assert len(data) == 1
        assert data[0]["name"] == "Food"


class TestCreateCategory:
    """Tests for POST /api/categories."""

    def test_create_category_success(self, client, init_db):
        """Should create a category with valid data."""
        response = client.post(
            "/api/categories",
            data=json.dumps({"name": "Transport", "color": "#3B82F6"}),
            content_type="application/json",
        )
        assert response.status_code == 201
        data = response.get_json()
        assert data["name"] == "Transport"
        assert data["color"] == "#3B82F6"

    def test_create_category_duplicate_name(self, client, seed_category):
        """Should return 400 when category name already exists."""
        response = client.post(
            "/api/categories",
            data=json.dumps({"name": "Food"}),
            content_type="application/json",
        )
        assert response.status_code == 400

    def test_create_category_missing_name(self, client, init_db):
        """Should return 400 when name is missing."""
        response = client.post(
            "/api/categories",
            data=json.dumps({"color": "#FF0000"}),
            content_type="application/json",
        )
        assert response.status_code == 400


class TestDeleteCategory:
    """Tests for DELETE /api/categories/:id."""

    def test_delete_category_success(self, client, seed_category):
        """Should delete a category with no expenses."""
        response = client.delete(f"/api/categories/{seed_category.id}")
        assert response.status_code == 200
        data = response.get_json()
        assert "deleted" in data["message"].lower()

    def test_delete_category_with_expenses_fails(self, client, seed_category):
        """Should return 409 when category has linked expenses."""
        # Create an expense linked to the category
        client.post(
            "/api/expenses",
            data=json.dumps({
                "amount": 25.00,
                "description": "Lunch",
                "category_id": seed_category.id,
                "date": "2025-01-15",
            }),
            content_type="application/json",
        )
        response = client.delete(f"/api/categories/{seed_category.id}")
        assert response.status_code == 409

    def test_delete_category_not_found(self, client, init_db):
        """Should return 404 for nonexistent category."""
        response = client.delete("/api/categories/9999")
        assert response.status_code == 404
