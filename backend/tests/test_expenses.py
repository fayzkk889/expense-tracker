"""Tests for expense API endpoints."""
import json


def _create_expense(client, category_id, **overrides):
    """Helper to create an expense via the API."""
    data = {
        "amount": 50.00,
        "description": "Test expense",
        "category_id": category_id,
        "date": "2025-01-15",
    }
    data.update(overrides)
    return client.post(
        "/api/expenses",
        data=json.dumps(data),
        content_type="application/json",
    )


class TestCreateExpense:
    """Tests for POST /api/expenses."""

    def test_create_expense_success(self, client, seed_category):
        """Should create an expense with valid data."""
        response = _create_expense(client, seed_category.id)
        assert response.status_code == 201
        data = response.get_json()
        assert float(data["amount"]) == 50.00
        assert data["description"] == "Test expense"

    def test_create_expense_invalid_amount(self, client, seed_category):
        """Should reject amount <= 0."""
        response = _create_expense(client, seed_category.id, amount=-5)
        assert response.status_code == 400

    def test_create_expense_future_date(self, client, seed_category):
        """Should reject a future date."""
        response = _create_expense(
            client, seed_category.id, date="2099-01-01"
        )
        assert response.status_code == 400

    def test_create_expense_nonexistent_category(self, client, init_db):
        """Should reject a nonexistent category_id."""
        response = _create_expense(client, 9999)
        assert response.status_code == 400


class TestUpdateExpense:
    """Tests for PUT /api/expenses/:id."""

    def test_update_expense_success(self, client, seed_category):
        """Should update an existing expense."""
        create_resp = _create_expense(client, seed_category.id)
        expense_id = create_resp.get_json()["id"]

        update_resp = client.put(
            f"/api/expenses/{expense_id}",
            data=json.dumps({
                "amount": 75.00,
                "description": "Updated expense",
                "category_id": seed_category.id,
                "date": "2025-01-20",
            }),
            content_type="application/json",
        )
        assert update_resp.status_code == 200
        data = update_resp.get_json()
        assert float(data["amount"]) == 75.00
        assert data["description"] == "Updated expense"


class TestDeleteExpense:
    """Tests for DELETE /api/expenses/:id."""

    def test_delete_expense_success(self, client, seed_category):
        """Should delete an existing expense."""
        create_resp = _create_expense(client, seed_category.id)
        expense_id = create_resp.get_json()["id"]

        response = client.delete(f"/api/expenses/{expense_id}")
        assert response.status_code == 200

    def test_delete_expense_not_found(self, client, init_db):
        """Should return 404 for nonexistent expense."""
        response = client.delete("/api/expenses/9999")
        assert response.status_code == 404


class TestGetExpense:
    """Tests for GET /api/expenses/:id."""

    def test_get_expense_not_found(self, client, init_db):
        """Should return 404 for nonexistent expense."""
        response = client.get("/api/expenses/9999")
        assert response.status_code == 404


class TestListExpenses:
    """Tests for GET /api/expenses with filters."""

    def test_list_expenses_with_filters(self, client, seed_category):
        """Should filter expenses by date range."""
        _create_expense(client, seed_category.id, date="2025-01-10")
        _create_expense(client, seed_category.id, date="2025-02-15")

        response = client.get(
            "/api/expenses?start_date=2025-01-01&end_date=2025-01-31"
        )
        assert response.status_code == 200
        data = response.get_json()
        assert len(data) == 1


class TestExpenseSummary:
    """Tests for GET /api/expenses/summary."""

    def test_expense_summary(self, client, seed_category):
        """Should return monthly totals grouped by category."""
        _create_expense(client, seed_category.id, amount=30, date="2025-01-10")
        _create_expense(client, seed_category.id, amount=70, date="2025-01-20")

        response = client.get("/api/expenses/summary?month=2025-01")
        assert response.status_code == 200
        data = response.get_json()
        assert data["month"] == "2025-01"
        assert data["total"] == 100.0
        assert len(data["categories"]) == 1
        assert data["categories"][0]["count"] == 2


class TestDeleteAllExpenses:
    """Tests for DELETE /api/expenses/all."""

    def test_delete_all_expenses_success(self, client, seed_category):
        """Should delete all expenses and return the count."""
        _create_expense(client, seed_category.id, date="2025-01-10")
        _create_expense(client, seed_category.id, date="2025-01-15")
        _create_expense(client, seed_category.id, date="2025-01-20")

        response = client.delete("/api/expenses/all")
        assert response.status_code == 200
        data = response.get_json()
        assert data["message"] == "All expenses deleted"
        assert data["count"] == 3

        # Verify no expenses remain
        list_resp = client.get("/api/expenses")
        assert list_resp.status_code == 200
        assert len(list_resp.get_json()) == 0

