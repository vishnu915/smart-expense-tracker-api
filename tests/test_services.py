"""Tests for the service (business logic) layer."""

from datetime import date
from pathlib import Path

import pytest

from src.exceptions import ExpenseNotFoundError
from src.schemas import ExpenseCreate
from src.services import ExpenseService
from src.storage import JSONStorage


@pytest.fixture
def service(tmp_path: Path) -> ExpenseService:
    """Provide an ExpenseService backed by an isolated temporary JSON file."""
    storage = JSONStorage(file_path=tmp_path / "expenses.json")
    return ExpenseService(storage=storage)


def make_expense(title: str, amount: float, category: str, day: str = "2026-07-01") -> ExpenseCreate:
    """Helper to build an ExpenseCreate payload for tests."""
    return ExpenseCreate(title=title, amount=amount, category=category, date=date.fromisoformat(day))


def test_add_expense_persists_and_returns_expense(service: ExpenseService) -> None:
    """Adding an expense should return it with a generated ID."""
    expense = service.add_expense(make_expense("Coffee", 4.5, "Food"))

    assert expense.id
    assert expense.title == "Coffee"
    assert expense.amount == 4.5
    assert expense.category == "Food"


def test_get_expenses_returns_all_added_expenses(service: ExpenseService) -> None:
    """Listing expenses should return every expense that was added."""
    service.add_expense(make_expense("Coffee", 4.5, "Food"))
    service.add_expense(make_expense("Bus ticket", 2.0, "Travel"))

    expenses = service.get_expenses()

    assert len(expenses) == 2


def test_get_expenses_filters_by_category_case_insensitively(service: ExpenseService) -> None:
    """Category filtering should ignore case differences."""
    service.add_expense(make_expense("Coffee", 4.5, "Food"))
    service.add_expense(make_expense("Bus ticket", 2.0, "Travel"))

    food_expenses = service.get_expenses(category="food")

    assert len(food_expenses) == 1
    assert food_expenses[0].title == "Coffee"


def test_get_total_sums_all_expenses(service: ExpenseService) -> None:
    """The overall total should be the sum of every expense amount."""
    service.add_expense(make_expense("Coffee", 4.5, "Food"))
    service.add_expense(make_expense("Bus ticket", 2.5, "Travel"))

    assert service.get_total() == 7.0


def test_get_total_returns_zero_for_empty_dataset(service: ExpenseService) -> None:
    """The total for an empty dataset should be zero, not an error."""
    assert service.get_total() == 0.0


def test_get_total_by_category_sums_only_matching_expenses(service: ExpenseService) -> None:
    """The category total should only include expenses in that category."""
    service.add_expense(make_expense("Coffee", 4.5, "Food"))
    service.add_expense(make_expense("Groceries", 20.0, "Food"))
    service.add_expense(make_expense("Bus ticket", 2.5, "Travel"))

    assert service.get_total_by_category("Food") == 24.5


def test_delete_expense_removes_it(service: ExpenseService) -> None:
    """Deleting an expense should remove it from subsequent listings."""
    expense = service.add_expense(make_expense("Coffee", 4.5, "Food"))

    service.delete_expense(expense.id)

    assert service.get_expenses() == []


def test_delete_nonexistent_expense_raises_not_found(service: ExpenseService) -> None:
    """Deleting an ID that doesn't exist should raise ExpenseNotFoundError."""
    with pytest.raises(ExpenseNotFoundError):
        service.delete_expense("does-not-exist")


def test_get_monthly_summary_groups_by_category(service: ExpenseService) -> None:
    """The monthly summary should total and group expenses within the given month."""
    service.add_expense(make_expense("Coffee", 4.5, "Food", day="2026-07-01"))
    service.add_expense(make_expense("Groceries", 20.0, "Food", day="2026-07-15"))
    service.add_expense(make_expense("Bus ticket", 2.5, "Travel", day="2026-06-15"))

    total, categories = service.get_monthly_summary("2026-07")

    assert total == 24.5
    assert categories == {"Food": 24.5}
