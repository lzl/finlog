"""Ledger service for managing financial records."""

import logging

from finlog.services.ai import AIService, ParsedRecord
from finlog.storage.json_store import JsonStore

logger = logging.getLogger(__name__)


class LedgerService:
    """Service for managing financial records."""

    def __init__(self, store: JsonStore, ai_service: AIService):
        """Initialize the ledger service.

        Args:
            store: JSON storage instance
            ai_service: AI service instance
        """
        self.store = store
        self.ai_service = ai_service

    async def process_message(self, user_id: int, message: str) -> str:
        """Process a user message and return a response.

        Args:
            user_id: Telegram user ID
            message: User's message text

        Returns:
            Response message to send back to user
        """
        try:
            # Route the message using AI
            router_result = await self.ai_service.route_message(message)

            if router_result.intent == "record":
                return await self._handle_record(
                    user_id, message, router_result.parsed_record
                )
            else:
                return await self._handle_analyze(
                    user_id, message, router_result.query_context
                )

        except Exception as e:
            logger.error(f"Error processing message for user {user_id}: {e}")
            return "❌ Sorry, something went wrong. Please try again."

    async def _handle_record(
        self,
        user_id: int,
        original_message: str,
        parsed: ParsedRecord | None,
    ) -> str:
        """Handle a record intent.

        Args:
            user_id: Telegram user ID
            original_message: Original user message
            parsed: Parsed record data from AI

        Returns:
            Response message
        """
        if parsed is None:
            return "❌ Could not parse the transaction. Please try again with more details."

        # Create and save the record
        record = self.ai_service.create_record_from_parsed(parsed, original_message)
        self.store.add_record(user_id, record)

        # Format response
        type_text = "Income" if parsed.type.value == "income" else "Expense"
        type_emoji = "💰" if parsed.type.value == "income" else "💸"

        return (
            f"✅ {type_text} recorded!\n\n"
            f"{type_emoji} **{parsed.amount:.2f} {parsed.currency}**\n"
            f"📁 Category: {parsed.category}\n"
            f"📝 Note: {original_message}"
        )

    async def _handle_analyze(
        self,
        user_id: int,
        question: str,
        query_context: str | None,
    ) -> str:
        """Handle an analyze intent.

        Args:
            user_id: Telegram user ID
            question: User's question
            query_context: Context extracted by router

        Returns:
            Analysis response
        """
        # Get user's records
        records = self.store.get_all_records(user_id)

        if not records:
            return (
                "📊 You don't have any records yet.\n\n"
                "Start by recording some transactions, for example:\n"
                '• "花了50元吃午饭"\n'
                '• "收到工资8000元"\n'
                '• "spent $20 on coffee"'
            )

        # Use AI to analyze records
        analysis = await self.ai_service.analyze_records(question, records)
        return f"📊 **Analysis**\n\n{analysis}"

    def get_user_summary(self, user_id: int) -> str:
        """Get a quick summary for a user.

        Args:
            user_id: Telegram user ID

        Returns:
            Summary message
        """
        summary = self.store.get_records_summary(user_id)

        if summary["total_records"] == 0:
            return "📊 No records yet."

        lines = [f"📊 **Summary** ({summary['total_records']} records)\n"]

        for currency, data in summary["by_currency"].items():
            net = data["income"] - data["expense"]
            net_emoji = "📈" if net >= 0 else "📉"

            lines.append(f"\n**{currency}**:")
            lines.append(f"  💰 Income: {data['income']:.2f}")
            lines.append(f"  💸 Expense: {data['expense']:.2f}")
            lines.append(f"  {net_emoji} Net: {net:.2f}")

        return "\n".join(lines)

