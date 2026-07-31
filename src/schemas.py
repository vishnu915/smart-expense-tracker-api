"""Pydantic v2 schemas for request validation and response serialization.

These schemas define the public API contract. They are intentionally kept
separate from the internal `Expense` model in models.py.
"""

import datetime

from pydantic import BaseModel, Field, field_validator, ConfigDict


class ExpenseCreate(BaseModel):
    """Schema for creating a new expense (request body for POST /expenses)."""

    title: str = Field(..., min_length=1, description="Short description of the expense.")
    amount: float = Field(..., gt=0, description="Expense amount. Must be greater than zero.")
    category: str = Field(..., min_length=1, description="Category the expense belongs to.")
    date: datetime.date = Field(..., description="Date the expense occurred (YYYY-MM-DD).")

    @field_validator("title", "category")
    @classmethod
    def strip_and_validate_not_blank(cls, value: str) -> str:
        """Trim whitespace and reject values that are empty once trimmed."""
        trimmed = value.strip()
        if not trimmed:
            raise ValueError("must not be empty or whitespace only")
        return trimmed


class ExpenseResponse(BaseModel):
    """Schema representing an expense returned by the API."""

    model_config = ConfigDict(from_attributes=True)

    id: str
    title: str
    amount: float
    category: str
    date: datetime.date


class TotalResponse(BaseModel):
    """Schema for the overall total endpoint (GET /expenses/total)."""

    total: float


class CategoryTotalResponse(BaseModel):
    """Schema for the per-category total endpoint (GET /expenses/total/{category})."""

    category: str
    total: float


class MonthlySummaryResponse(BaseModel):
    """Schema for the monthly summary bonus endpoint."""

    month: str
    total: float
    categories: dict[str, float]
