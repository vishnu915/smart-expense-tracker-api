"""JSON file storage layer.

Responsible solely for reading and writing expense data to disk as JSON.
Contains no business logic - that belongs in services.py. The service
layer works with plain dictionaries returned by this module (or passes
dictionaries in to be persisted); it is unaware of *how* or *where* the
data is stored.
"""

import json
import logging
import threading
from pathlib import Path
from typing import Any

from src.config import DATA_DIR, DATA_FILE
from src.exceptions import StorageError

logger = logging.getLogger(__name__)

# A single process-wide lock guards all file access. FastAPI can serve
# requests concurrently (via threads/async tasks), and this file is the
# only shared, mutable piece of state in the application, so a simple lock
# is sufficient to prevent concurrent writes from corrupting the file.
_file_lock = threading.Lock()


class JSONStorage:
    """Handles safe reads and writes of expense data to a JSON file."""

    def __init__(self, file_path: Path = DATA_FILE) -> None:
        self._file_path = file_path
        self._ensure_file_exists()

    def _ensure_file_exists(self) -> None:
        """Create the data directory and JSON file if they do not exist."""
        try:
            DATA_DIR.mkdir(parents=True, exist_ok=True)
            if not self._file_path.exists():
                self._write_raw([])
                logger.info("Created new storage file at %s", self._file_path)
        except OSError as exc:
            raise StorageError(f"could not initialize data file: {exc}") from exc

    def _write_raw(self, records: list[dict[str, Any]]) -> None:
        """Write records to disk atomically.

        Writes to a temporary file first, then replaces the target file.
        This prevents leaving a half-written, corrupted JSON file behind if
        the process crashes mid-write.
        """
        temp_path = self._file_path.with_suffix(".tmp")
        try:
            with temp_path.open("w", encoding="utf-8") as temp_file:
                json.dump(records, temp_file, indent=2)
            temp_path.replace(self._file_path)
        except OSError as exc:
            raise StorageError(f"failed to write data file: {exc}") from exc

    def read_all(self) -> list[dict[str, Any]]:
        """Read and return all expense records as a list of dictionaries."""
        with _file_lock:
            try:
                with self._file_path.open("r", encoding="utf-8") as file:
                    content = file.read().strip()
                    if not content:
                        return []
                    return json.loads(content)
            except FileNotFoundError:
                # Self-heal: recreate the file if it was deleted externally.
                self._ensure_file_exists()
                return []
            except json.JSONDecodeError as exc:
                raise StorageError(f"data file contains invalid JSON: {exc}") from exc
            except OSError as exc:
                raise StorageError(f"failed to read data file: {exc}") from exc

    def write_all(self, records: list[dict[str, Any]]) -> None:
        """Overwrite the storage file with the given list of records."""
        with _file_lock:
            self._write_raw(records)
