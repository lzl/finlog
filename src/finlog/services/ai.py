"""AI service for intent routing and financial analysis using Google Gemini."""

import json
import logging
from typing import Optional

from google import genai
from google.genai import types
from pydantic import BaseModel

from finlog.models.record import Record, RecordType

logger = logging.getLogger(__name__)


class ParsedRecord(BaseModel):
    """Parsed record data from AI."""

    amount: float
    currency: str
    type: RecordType
    category: str


class RouterResult(BaseModel):
    """Result from the AI router."""

    intent: str  # "record" or "analyze"
    parsed_record: Optional[ParsedRecord] = None
    query_context: Optional[str] = None  # For analyze intent


class AIService:
    """AI service for routing and analysis using Google Gemini."""

    ROUTER_SYSTEM_PROMPT = """You are a financial assistant that helps users track their expenses and income.

Your task is to analyze the user's message and determine their intent:
1. "record" - User wants to record a financial transaction (expense or income)
2. "analyze" - User wants to analyze/query their financial records

IMPORTANT: Respond ONLY with valid JSON, no other text.

For "record" intent, extract:
- amount: The numerical amount (required)
- currency: Currency code based on context/language:
  - Chinese text → "CNY"
  - English with $ or USD → "USD"
  - HKD, HK$ → "HKD"
  - JPY, ¥ (Japanese context) → "JPY"
  - EUR, € → "EUR"
  - Default to "CNY" if unclear
- type: "expense" or "income"
- category: A brief category in English (e.g., "Food", "Transport", "Shopping", "Entertainment", "Salary", "Healthcare", "Utilities")

For "analyze" intent, extract:
- query_context: Brief description of what the user wants to know

Response format:
{
  "intent": "record" | "analyze",
  "parsed_record": {  // Only for record intent
    "amount": number,
    "currency": "CNY" | "USD" | "HKD" | "JPY" | "EUR",
    "type": "expense" | "income",
    "category": "string"
  },
  "query_context": "string"  // Only for analyze intent
}

Examples:
- "花了50块吃午饭" → {"intent": "record", "parsed_record": {"amount": 50, "currency": "CNY", "type": "expense", "category": "Food"}}
- "收到工资8000元" → {"intent": "record", "parsed_record": {"amount": 8000, "currency": "CNY", "type": "income", "category": "Salary"}}
- "spent $20 on coffee" → {"intent": "record", "parsed_record": {"amount": 20, "currency": "USD", "type": "expense", "category": "Food"}}
- "这个月花了多少钱" → {"intent": "analyze", "query_context": "monthly total expenses"}
- "今天消费汇总" → {"intent": "analyze", "query_context": "today's spending summary"}"""

    ANALYZER_SYSTEM_PROMPT = """You are a financial analyst assistant. Analyze the user's financial records and answer their question.

You will receive:
1. The user's question
2. Their financial records in JSON format

Provide a clear, helpful response in the same language as the user's question.
Include relevant statistics, trends, or insights based on their data.
Format numbers nicely and use appropriate currency symbols.
If there's no relevant data, let them know politely."""

    def __init__(self, api_key: str, router_model: str, analyzer_model: str):
        """Initialize the AI service.

        Args:
            api_key: Google Gemini API key
            router_model: Model name for routing (e.g., gemini-2.0-flash-lite)
            analyzer_model: Model name for analysis (e.g., gemini-2.0-flash)
        """
        self.client = genai.Client(api_key=api_key)
        self.router_model = router_model
        self.analyzer_model = analyzer_model

    async def route_message(self, message: str) -> RouterResult:
        """Route a user message to determine intent.

        Args:
            message: User's message text

        Returns:
            RouterResult with intent and parsed data
        """
        try:
            response = await self.client.aio.models.generate_content(
                model=self.router_model,
                contents=message,
                config=types.GenerateContentConfig(
                    system_instruction=self.ROUTER_SYSTEM_PROMPT,
                    temperature=0.1,  # Low temperature for consistent parsing
                    response_mime_type="application/json",
                ),
            )

            result_text = response.text.strip()
            logger.debug(f"Router response: {result_text}")

            # Parse JSON response
            data = json.loads(result_text)
            return RouterResult.model_validate(data)

        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse router response: {e}")
            # Default to analyze if parsing fails
            return RouterResult(intent="analyze", query_context=message)
        except Exception as e:
            logger.error(f"Router error: {e}")
            raise

    async def analyze_records(
        self, question: str, records: list[Record]
    ) -> str:
        """Analyze user's financial records and answer their question.

        Args:
            question: User's question
            records: List of user's records

        Returns:
            AI-generated analysis response
        """
        # Prepare records data for the prompt
        records_data = [
            {
                "amount": r.amount,
                "currency": r.currency,
                "type": r.type.value,
                "category": r.category,
                "description": r.description,
                "date": r.created_at,
            }
            for r in records
        ]

        prompt = f"""User question: {question}

Financial records (total {len(records)} records):
{json.dumps(records_data, ensure_ascii=False, indent=2)}

Please analyze the data and answer the user's question."""

        try:
            response = await self.client.aio.models.generate_content(
                model=self.analyzer_model,
                contents=prompt,
                config=types.GenerateContentConfig(
                    system_instruction=self.ANALYZER_SYSTEM_PROMPT,
                    temperature=0.7,
                ),
            )

            return response.text.strip()

        except Exception as e:
            logger.error(f"Analysis error: {e}")
            raise

    def create_record_from_parsed(
        self, parsed: ParsedRecord, original_message: str
    ) -> Record:
        """Create a Record from parsed AI data.

        Args:
            parsed: Parsed record data from AI
            original_message: Original user message

        Returns:
            A new Record instance
        """
        return Record(
            amount=parsed.amount,
            currency=parsed.currency,
            type=parsed.type,
            category=parsed.category,
            description=original_message,
        )

