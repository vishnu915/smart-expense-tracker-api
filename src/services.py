"""Service layer: business logic for managing expenses.

Routes call into this layer; this layer calls into the storage layer.
Routes should never talk to storage.py directly.
"""

import logging

from src.exceptions import ExpenseNotFoundError
from src.models import Expense
from src.schemas import ExpenseCreate
from src.storage import JSONStorage
from src.utils import generate_expense_id, round_currency

logger = logging.getLogger(__name__)


class ExpenseService:
    """Encapsulates all business logic for expense management."""

    def __init__(self, storage: JSONStorage) -> None:
        self._storage = storage

    def add_expense(self, expense_data: ExpenseCreate) -> Expense:
        """Create and persist a new expense, returning the created record."""
        expense = Expense(
            id=generate_expense_id(),
            title=expense_data.title,
            amount=round_currency(expense_data.amount),
            category=expense_data.category,
            date=expense_data.date,
        )

        records = self._storage.read_all()
        records.append(expense.to_dict())
        self._storage.write_all(records)

        logger.info("Expense created: id=%s title=%r amount=%.2f", expense.id, expense.title, expense.amount)
        return expense

    def get_expenses(self, category: str | None = None) -> list[Expense]:
        """Return all expenses, optionally filtered by category.

        The filter is case-insensitive so callers don't need to know the
        exact casing used when the expense was created.
        """
        records = self._storage.read_all()
        expenses = [Expense.from_dict(record) for record in records]

        if category is not None:
            normalized_category = category.strip().lower()
            expenses = [expense for expense in expenses if expense.category.lower() == normalized_category]

        return expenses

    def get_total(self) -> float:
        """Return the sum of all expense amounts."""
        expenses = self.get_expenses()
        return round_currency(sum(expense.amount for expense in expenses))

    def get_total_by_category(self, category: str) -> float:
        """Return the sum of expense amounts for a single category."""
        expenses = self.get_expenses(category=category)
        return round_currency(sum(expense.amount for expense in expenses))

    def delete_expense(self, expense_id: str) -> None:
        """Delete the expense with the given ID.

        Raises:
            ExpenseNotFoundError: if no expense with that ID exists.
        """
        records = self._storage.read_all()
        remaining_records = [record for record in records if record["id"] != expense_id]

        if len(remaining_records) == len(records):
            logger.warning("Attempted to delete non-existent expense: id=%s", expense_id)
            raise ExpenseNotFoundError(expense_id)

        self._storage.write_all(remaining_records)
        logger.info("Expense deleted: id=%s", expense_id)

    def get_monthly_summary(self, month: str) -> tuple[float, dict[str, float]]:
        """Return the total and per-category breakdown for a given month.

        Args:
            month: Month string in "YYYY-MM" format.

        Returns:
            A tuple of (overall_total, {category: total}).
        """
        expenses = self.get_expenses()
        month_expenses = [expense for expense in expenses if expense.date.strftime("%Y-%m") == month]

        total = round_currency(sum(expense.amount for expense in month_expenses))

        category_totals: dict[str, float] = {}
        for expense in month_expenses:
            category_totals[expense.category] = category_totals.get(expense.category, 0.0) + expense.amount
        category_totals = {category: round_currency(amount) for category, amount in category_totals.items()}

        return total, category_totals
