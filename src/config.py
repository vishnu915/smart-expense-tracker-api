"""Application configuration.

Centralizes settings such as file paths and logging configuration so they
are not scattered (or hard-coded) across the codebase.
"""

import logging
from pathlib import Path

# Base directory of the project (two levels up from this file: src/ -> project root)
BASE_DIR = Path(__file__).resolve().parent.parent

# Directory and file used for JSON-based persistence.
DATA_DIR = BASE_DIR / "data"
DATA_FILE = DATA_DIR / "expenses.json"

# API metadata
APP_TITLE = "Smart Expense Tracker API"
APP_DESCRIPTION = (
    "A simple, file-backed REST API for tracking personal expenses: "
    "create, list, filter, total, and delete expenses."
)
APP_VERSION = "1.0.0"


def configure_logging() -> None:
    """Configure application-wide logging.

    Uses a simple stream handler with a readable format. Called once at
    application startup (see src/main.py).
    """
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )
