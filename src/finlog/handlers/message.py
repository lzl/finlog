"""Telegram message handlers."""

import logging

from telegram import Update
from telegram.error import BadRequest
from telegram.ext import ContextTypes

from finlog.services.ledger import LedgerService

logger = logging.getLogger(__name__)


class MessageHandler:
    """Handler for Telegram messages."""

    def __init__(self, ledger_service: LedgerService):
        """Initialize the message handler.

        Args:
            ledger_service: Ledger service instance
        """
        self.ledger_service = ledger_service

    async def handle_start(
        self, update: Update, context: ContextTypes.DEFAULT_TYPE
    ) -> None:
        """Handle the /start command.

        Args:
            update: Telegram update
            context: Callback context
        """
        if update.effective_user is None or update.message is None:
            return

        user = update.effective_user
        welcome_message = (
            f"👋 Hello, {user.first_name}!\n\n"
            "I'm **FinLog**, your personal finance assistant.\n\n"
            "💡 **How to use:**\n"
            "• Just tell me about your expenses or income in natural language\n"
            "• Ask me questions about your spending\n\n"
            "📝 **Examples:**\n"
            '• "spent $20 on lunch" (Record expense)\n'
            '• "received salary $3000" (Record income)\n'
            '• "bought coffee for 5 euros" (Record in EUR)\n'
            '• "how much did I spend this month" (Query expenses)\n'
            '• "today\'s summary" (Today\'s summary)\n\n'
            "Start by telling me about a transaction! 🚀"
        )
        await update.message.reply_text(welcome_message, parse_mode="Markdown")

    async def handle_message(
        self, update: Update, context: ContextTypes.DEFAULT_TYPE
    ) -> None:
        """Handle incoming text messages.

        Args:
            update: Telegram update
            context: Callback context
        """
        if update.effective_user is None or update.message is None:
            return

        user_id = update.effective_user.id
        message_text = update.message.text

        if not message_text:
            return

        logger.info(f"Received message from user {user_id}: {message_text[:50]}...")

        # Process the message through ledger service
        response = await self.ledger_service.process_message(user_id, message_text)

        # Try to send with Markdown, fall back to plain text if parsing fails
        try:
            await update.message.reply_text(response, parse_mode="Markdown")
        except BadRequest as e:
            if "Can't parse entities" in str(e):
                logger.warning(f"Markdown parse error, sending as plain text: {e}")
                await update.message.reply_text(response)
            else:
                raise

    async def handle_error(
        self, update: object, context: ContextTypes.DEFAULT_TYPE
    ) -> None:
        """Handle errors.

        Args:
            update: Telegram update
            context: Callback context with error info
        """
        logger.error(f"Error handling update: {context.error}")

        if isinstance(update, Update) and update.message:
            await update.message.reply_text(
                "❌ An error occurred. Please try again later."
            )

