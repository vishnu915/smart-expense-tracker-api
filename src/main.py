"""Application entrypoint for the Smart Expense Tracker API."""

import logging

from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse

from src.config import APP_DESCRIPTION, APP_TITLE, APP_VERSION, configure_logging
from src.exceptions import ExpenseTrackerError, StorageError
from src.routes import router as expenses_router

configure_logging()
logger = logging.getLogger(__name__)

app = FastAPI(
    title=APP_TITLE,
    description=APP_DESCRIPTION,
    version=APP_VERSION,
)

app.include_router(expenses_router)


@app.exception_handler(StorageError)
async def storage_error_handler(request: Request, exc: StorageError) -> JSONResponse:
    """Return a consistent 500 response when the JSON storage layer fails."""
    logger.error("Storage error while handling %s %s: %s", request.method, request.url.path, exc)
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"detail": "An internal storage error occurred. Please try again later."},
    )


@app.exception_handler(ExpenseTrackerError)
async def expense_tracker_error_handler(request: Request, exc: ExpenseTrackerError) -> JSONResponse:
    """Fallback handler for any other domain-specific error."""
    logger.error("Unhandled application error while handling %s %s: %s", request.method, request.url.path, exc)
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"detail": "An unexpected error occurred."},
    )


@app.get("/", tags=["Health"])
def health_check() -> dict[str, str]:
    """Simple health check endpoint."""
    return {"status": "ok", "service": APP_TITLE}
