"""Custom application exceptions.

Defining domain-specific exceptions keeps the service layer decoupled from
HTTP concerns (HTTPException, status codes). The API layer (routes.py) is
responsible for translating these into appropriate HTTP responses.
"""


class ExpenseTrackerError(Exception):
    """Base class for all application-specific errors."""


class ExpenseNotFoundError(ExpenseTrackerError):
    """Raised when an expense with the given ID does not exist."""

    def __init__(self, expense_id: str) -> None:
        self.expense_id = expense_id
        super().__init__(f"Expense with id '{expense_id}' was not found.")


class StorageError(ExpenseTrackerError):
    """Raised when reading from or writing to the JSON storage file fails."""

    def __init__(self, message: str) -> None:
        super().__init__(f"Storage operation failed: {message}")
