"""Tests for the HTTP API layer (routes)."""

from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from src.main import app
from src.routes import get_expense_service
from src.services import ExpenseService
from src.storage import JSONStorage


@pytest.fixture
def client(tmp_path: Path) -> TestClient:
    """Provide a TestClient wired to an isolated, temporary JSON file.

    Overrides the `get_expense_service` dependency so each test runs
    against its own storage file instead of the real data/expenses.json,
    keeping tests independent and deterministic.
    """
    storage = JSONStorage(file_path=tmp_path / "expenses.json")
    test_service = ExpenseService(storage=storage)

    app.dependency_overrides[get_expense_service] = lambda: test_service
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


def create_sample_expense(client: TestClient, title: str = "Coffee", amount: float = 4.5, category: str = "Food", expense_date: str = "2026-07-01") -> dict:
    """Helper to create an expense via the API and return the response JSON."""
    response = client.post(
        "/expenses",
        json={"title": title, "amount": amount, "category": category, "date": expense_date},
    )
    return response.json()


def test_create_expense_returns_201_and_expense(client: TestClient) -> None:
    """POST /expenses should create an expense and return it with a 201 status."""
    response = client.post(
        "/expenses",
        json={"title": "Coffee", "amount": 4.5, "category": "Food", "date": "2026-07-01"},
    )

    assert response.status_code == 201
    body = response.json()
    assert body["title"] == "Coffee"
    assert body["amount"] == 4.5
    assert "id" in body


def test_create_expense_rejects_empty_title(client: TestClient) -> None:
    """An empty title should be rejected with a 422 validation error."""
    response = client.post(
        "/expenses",
        json={"title": "   ", "amount": 4.5, "category": "Food", "date": "2026-07-01"},
    )

    assert response.status_code == 422


def test_create_expense_rejects_non_positive_amount(client: TestClient) -> None:
    """An amount of zero or less should be rejected with a 422 validation error."""
    response = client.post(
        "/expenses",
        json={"title": "Coffee", "amount": 0, "category": "Food", "date": "2026-07-01"},
    )

    assert response.status_code == 422


def test_create_expense_rejects_invalid_date(client: TestClient) -> None:
    """A malformed date should be rejected with a 422 validation error."""
    response = client.post(
        "/expenses",
        json={"title": "Coffee", "amount": 4.5, "category": "Food", "date": "not-a-date"},
    )

    assert response.status_code == 422


def test_list_expenses_returns_empty_list_when_no_data(client: TestClient) -> None:
    """GET /expenses should return an empty list when no expenses exist."""
    response = client.get("/expenses")

    assert response.status_code == 200
    assert response.json() == []


def test_list_expenses_returns_all_created_expenses(client: TestClient) -> None:
    """GET /expenses should return every expense that was created."""
    create_sample_expense(client, title="Coffee", category="Food")
    create_sample_expense(client, title="Bus ticket", category="Travel")

    response = client.get("/expenses")

    assert response.status_code == 200
    assert len(response.json()) == 2


def test_list_expenses_filters_by_category(client: TestClient) -> None:
    """GET /expenses?category=X should only return expenses in that category."""
    create_sample_expense(client, title="Coffee", category="Food")
    create_sample_expense(client, title="Bus ticket", category="Travel")

    response = client.get("/expenses", params={"category": "Food"})

    assert response.status_code == 200
    results = response.json()
    assert len(results) == 1
    assert results[0]["title"] == "Coffee"


def test_get_total_expenses(client: TestClient) -> None:
    """GET /expenses/total should return the sum of all expense amounts."""
    create_sample_expense(client, amount=4.5, category="Food")
    create_sample_expense(client, amount=2.5, category="Travel")

    response = client.get("/expenses/total")

    assert response.status_code == 200
    assert response.json() == {"total": 7.0}


def test_get_total_by_category(client: TestClient) -> None:
    """GET /expenses/total/{category} should return the sum for that category only."""
    create_sample_expense(client, amount=4.5, category="Food")
    create_sample_expense(client, amount=20.0, category="Food")
    create_sample_expense(client, amount=2.5, category="Travel")

    response = client.get("/expenses/total/Food")

    assert response.status_code == 200
    assert response.json() == {"category": "Food", "total": 24.5}


def test_delete_expense_returns_204(client: TestClient) -> None:
    """DELETE /expenses/{id} should remove the expense and return 204."""
    created = create_sample_expense(client)

    response = client.delete(f"/expenses/{created['id']}")

    assert response.status_code == 204
    assert client.get("/expenses").json() == []


def test_delete_nonexistent_expense_returns_404(client: TestClient) -> None:
    """DELETE /expenses/{id} should return 404 for an unknown ID."""
    response = client.delete("/expenses/does-not-exist")

    assert response.status_code == 404


def test_monthly_summary_returns_totals_by_category(client: TestClient) -> None:
    """GET /expenses/summary/monthly should group totals by category for a given month."""
    create_sample_expense(client, amount=4.5, category="Food", expense_date="2026-07-01")
    create_sample_expense(client, amount=20.0, category="Food", expense_date="2026-07-15")
    create_sample_expense(client, amount=2.5, category="Travel", expense_date="2026-06-15")

    response = client.get("/expenses/summary/monthly", params={"month": "2026-07"})

    assert response.status_code == 200
    body = response.json()
    assert body["month"] == "2026-07"
    assert body["total"] == 24.5
    assert body["categories"] == {"Food": 24.5}
