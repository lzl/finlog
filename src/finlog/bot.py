"""FinLog Telegram Bot entry point."""

import logging

from telegram.ext import Application, CommandHandler, MessageHandler as TGMessageHandler, filters

from finlog.config import get_settings
from finlog.handlers.message import MessageHandler
from finlog.services.ai import AIService
from finlog.services.ledger import LedgerService
from finlog.storage.json_store import JsonStore

# Configure logging
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger(__name__)


def create_application() -> Application:
    """Create and configure the Telegram bot application.

    Returns:
        Configured Application instance
    """
    settings = get_settings()

    # Initialize services
    store = JsonStore(data_dir=settings.data_dir)
    ai_service = AIService(
        api_key=settings.gemini_api_key,
        router_model=settings.gemini_router_model,
        analyzer_model=settings.gemini_analyzer_model,
    )
    ledger_service = LedgerService(store=store, ai_service=ai_service)
    message_handler = MessageHandler(ledger_service=ledger_service)

    # Build application
    application = Application.builder().token(settings.telegram_bot_token).build()

    # Register handlers
    application.add_handler(CommandHandler("start", message_handler.handle_start))
    application.add_handler(
        TGMessageHandler(filters.TEXT & ~filters.COMMAND, message_handler.handle_message)
    )
    application.add_error_handler(message_handler.handle_error)

    logger.info("Application created successfully")
    return application


def main() -> None:
    """Run the bot with webhook."""
    settings = get_settings()
    application = create_application()

    logger.info(f"Starting webhook on port {settings.webhook_port}")
    logger.info(f"Webhook URL: {settings.webhook_url}")

    # Run with webhook
    application.run_webhook(
        listen="0.0.0.0",
        port=settings.webhook_port,
        secret_token=settings.webhook_secret if settings.webhook_secret else None,
        webhook_url=settings.webhook_url,
    )


if __name__ == "__main__":
    main()

