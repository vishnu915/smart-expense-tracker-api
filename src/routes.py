"""API routes for the Smart Expense Tracker.

Routes are intentionally thin: they validate input via Pydantic schemas
(handled automatically by FastAPI), delegate to the service layer, and
translate domain exceptions into HTTP responses. No business logic lives
here.
"""

import logging
import re
from functools import lru_cache

from fastapi import APIRouter, Depends, HTTPException, Query, status

from src.exceptions import ExpenseNotFoundError
from src.schemas import (
    CategoryTotalResponse,
    ExpenseCreate,
    ExpenseResponse,
    MonthlySummaryResponse,
    TotalResponse,
)
from src.services import ExpenseService
from src.storage import JSONStorage

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/expenses", tags=["Expenses"])

MONTH_PATTERN = re.compile(r"^\d{4}-(0[1-9]|1[0-2])$")


@lru_cache
def get_expense_service() -> ExpenseService:
    """Provide a singleton ExpenseService instance via dependency injection.

    lru_cache ensures the same storage/service instance is reused across
    requests, avoiding unnecessary object creation while keeping the
    dependency easily overridable in tests (via FastAPI's
    `app.dependency_overrides`).
    """
    return ExpenseService(storage=JSONStorage())


@router.post("", response_model=ExpenseResponse, status_code=status.HTTP_201_CREATED)
def create_expense(
    expense_data: ExpenseCreate,
    service: ExpenseService = Depends(get_expense_service),
) -> ExpenseResponse:
    """Create a new expense."""
    expense = service.add_expense(expense_data)
    return ExpenseResponse.model_validate(expense)


@router.get("", response_model=list[ExpenseResponse])
def list_expenses(
    category: str | None = Query(default=None, description="Filter expenses by category."),
    service: ExpenseService = Depends(get_expense_service),
) -> list[ExpenseResponse]:
    """List all expenses, optionally filtered by category."""
    expenses = service.get_expenses(category=category)
    return [ExpenseResponse.model_validate(expense) for expense in expenses]


@router.get("/total", response_model=TotalResponse)
def get_total_expenses(service: ExpenseService = Depends(get_expense_service)) -> TotalResponse:
    """Return the total of all expenses."""
    return TotalResponse(total=service.get_total())


@router.get("/summary/monthly", response_model=MonthlySummaryResponse)
def get_monthly_summary(
    month: str = Query(..., description="Month to summarize, in YYYY-MM format."),
    service: ExpenseService = Depends(get_expense_service),
) -> MonthlySummaryResponse:
    """Return the total and per-category breakdown of expenses for a given month."""
    if not MONTH_PATTERN.match(month):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid month format. Expected YYYY-MM (e.g. 2026-07).",
        )

    total, categories = service.get_monthly_summary(month)
    return MonthlySummaryResponse(month=month, total=total, categories=categories)


@router.get("/total/{category}", response_model=CategoryTotalResponse)
def get_total_by_category(
    category: str,
    service: ExpenseService = Depends(get_expense_service),
) -> CategoryTotalResponse:
    """Return the total of expenses for a specific category."""
    total = service.get_total_by_category(category)
    return CategoryTotalResponse(category=category, total=total)


@router.delete("/{expense_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_expense(
    expense_id: str,
    service: ExpenseService = Depends(get_expense_service),
) -> None:
    """Delete an expense by its ID."""
    try:
        service.delete_expense(expense_id)
    except ExpenseNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
