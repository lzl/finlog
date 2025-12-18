"""Data models for financial records."""

from datetime import datetime, timezone
from enum import Enum
from uuid import uuid4

from pydantic import BaseModel, Field


class RecordType(str, Enum):
    """Type of financial record."""

    EXPENSE = "expense"
    INCOME = "income"


class Record(BaseModel):
    """A single financial record."""

    id: str = Field(default_factory=lambda: str(uuid4()))
    amount: float = Field(..., gt=0, description="Transaction amount")
    currency: str = Field(..., description="Currency code (CNY/USD/HKD/JPY)")
    type: RecordType = Field(..., description="Transaction type")
    category: str = Field(..., description="AI-identified category")
    description: str = Field(..., description="Original user input")
    created_at: str = Field(
        default_factory=lambda: datetime.now(timezone.utc).isoformat()
    )

    def to_display_string(self) -> str:
        """Format record for display to user."""
        type_emoji = "💰" if self.type == RecordType.INCOME else "💸"
        return (
            f"{type_emoji} {self.amount:.2f} {self.currency} | "
            f"{self.category} | {self.description}"
        )

