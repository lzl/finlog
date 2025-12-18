"""JSON file storage for user records."""

import json
import logging
from pathlib import Path
from typing import Optional

from finlog.models.record import Record

logger = logging.getLogger(__name__)


class JsonStore:
    """JSON file-based storage for user records.

    Each user has their own JSON file: data/{user_id}.json
    """

    def __init__(self, data_dir: str = "data"):
        """Initialize the JSON store.

        Args:
            data_dir: Directory to store JSON files
        """
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(parents=True, exist_ok=True)

    def _get_user_file(self, user_id: int) -> Path:
        """Get the JSON file path for a user."""
        return self.data_dir / f"{user_id}.json"

    def _load_records(self, user_id: int) -> list[Record]:
        """Load all records for a user."""
        file_path = self._get_user_file(user_id)

        if not file_path.exists():
            return []

        try:
            with open(file_path, "r", encoding="utf-8") as f:
                data = json.load(f)
                return [Record.model_validate(r) for r in data]
        except (json.JSONDecodeError, ValueError) as e:
            logger.error(f"Failed to load records for user {user_id}: {e}")
            return []

    def _save_records(self, user_id: int, records: list[Record]) -> None:
        """Save all records for a user."""
        file_path = self._get_user_file(user_id)

        with open(file_path, "w", encoding="utf-8") as f:
            json.dump(
                [r.model_dump() for r in records],
                f,
                ensure_ascii=False,
                indent=2,
            )

    def add_record(self, user_id: int, record: Record) -> Record:
        """Add a new record for a user.

        Args:
            user_id: Telegram user ID
            record: Record to add

        Returns:
            The added record
        """
        records = self._load_records(user_id)
        records.append(record)
        self._save_records(user_id, records)
        logger.info(f"Added record {record.id} for user {user_id}")
        return record

    def get_all_records(self, user_id: int) -> list[Record]:
        """Get all records for a user.

        Args:
            user_id: Telegram user ID

        Returns:
            List of all records
        """
        return self._load_records(user_id)

    def get_record_by_id(self, user_id: int, record_id: str) -> Optional[Record]:
        """Get a specific record by ID.

        Args:
            user_id: Telegram user ID
            record_id: Record ID

        Returns:
            The record if found, None otherwise
        """
        records = self._load_records(user_id)
        for record in records:
            if record.id == record_id:
                return record
        return None

    def delete_record(self, user_id: int, record_id: str) -> bool:
        """Delete a record by ID.

        Args:
            user_id: Telegram user ID
            record_id: Record ID

        Returns:
            True if deleted, False if not found
        """
        records = self._load_records(user_id)
        original_count = len(records)
        records = [r for r in records if r.id != record_id]

        if len(records) < original_count:
            self._save_records(user_id, records)
            logger.info(f"Deleted record {record_id} for user {user_id}")
            return True

        return False

    def get_records_summary(self, user_id: int) -> dict:
        """Get a summary of user's records.

        Args:
            user_id: Telegram user ID

        Returns:
            Summary dict with total counts and amounts by currency
        """
        records = self._load_records(user_id)

        summary: dict = {
            "total_records": len(records),
            "by_currency": {},
        }

        for record in records:
            currency = record.currency
            if currency not in summary["by_currency"]:
                summary["by_currency"][currency] = {
                    "income": 0.0,
                    "expense": 0.0,
                    "count": 0,
                }

            summary["by_currency"][currency]["count"] += 1
            if record.type.value == "income":
                summary["by_currency"][currency]["income"] += record.amount
            else:
                summary["by_currency"][currency]["expense"] += record.amount

        return summary

