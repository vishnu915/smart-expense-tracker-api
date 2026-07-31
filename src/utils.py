"""Small, reusable helper functions shared across layers."""

import uuid


def generate_expense_id() -> str:
    """Generate a unique identifier for a new expense.

    Uses UUID4 to guarantee uniqueness without relying on a database
    sequence or external service.
    """
    return str(uuid.uuid4())


def round_currency(value: float) -> float:
    """Round a monetary value to 2 decimal places.

    Centralizing this avoids inconsistent rounding/floating point display
    across different endpoints (e.g. totals vs individual amounts).
    """
    return round(value, 2)
