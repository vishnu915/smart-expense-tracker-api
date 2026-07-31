"""Internal domain model(s).

This module defines the internal representation of an Expense, as used by
the storage and service layers. It is intentionally kept separate from the
API-facing Pydantic schemas in schemas.py: the model represents "what an
expense is" internally, while schemas represent "what the API accepts and
returns". Keeping them separate lets either evolve independently.
"""

import datetime
from dataclasses import dataclass, asdict
from typing import Any


@dataclass(frozen=True)
class Expense:
    """Represents a single expense record stored in the system."""

    id: str
    title: str
    amount: float
    category: str
    date: datetime.date

    def to_dict(self) -> dict[str, Any]:
        """Convert the expense into a JSON-serializable dictionary."""
        data = asdict(self)
        data["date"] = self.date.isoformat()
        return data

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "Expense":
        """Build an Expense from a plain dictionary (e.g. loaded from JSON)."""
        return cls(
            id=data["id"],
            title=data["title"],
            amount=float(data["amount"]),
            category=data["category"],
            date=datetime.date.fromisoformat(data["date"]),
        )
