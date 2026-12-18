import json
import os
from dotenv import load_dotenv
from google import genai
from google.genai import types
from pydantic import BaseModel, Field

load_dotenv()


class InvestmentMemo(BaseModel):
    executive_summary: str = Field(
        description="2-3 sentence overview of the company and thesis."
    )
    fundamentals_verdict: str = Field(
        description="Assessment of valuation, growth, margins, and debt."
    )
    bull_case: list[str] = Field(
        description="3 concrete bullish arguments backed by the provided metrics."
    )
    bear_case: list[str] = Field(
        description="3 concrete bearish arguments or risks backed by the metrics."
    )
    risk_manager_verdict: str = Field(
        description="Position-sizing or risk warning based on volatility and max drawdown."
    )
    rating: str = Field(
        description="One of: Buy, Hold, Watchlist, or Avoid."
    )
    confidence_note: str = Field(
        description="1 sentence stating what data is missing or could change this view."
    )


def generate_investment_memo(snapshot: dict) -> InvestmentMemo:
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise RuntimeError("GEMINI_API_KEY is missing. Check your .env file.")

    client = genai.Client(api_key=api_key)

    prompt = f"""
You are an investment committee made up of 4 specialists:
1. Fundamentals Analyst: evaluates valuation, profitability, and balance sheet.
2. Bull Analyst: argues why the stock could outperform.
3. Bear Analyst: argues why the stock could underperform.
4. Risk Manager: evaluates volatility and max drawdown to give a disciplined rating.

CRITICAL RULES:
- Use ONLY the data in the JSON snapshot below.
- Do NOT invent revenue, earnings, or price numbers. If a field is null, explicitly note it as missing.
- Keep bullet points sharp and finance-focused.

STOCK SNAPSHOT:
{json.dumps(snapshot, indent=2)}
"""

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt,
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            response_schema=InvestmentMemo,
            temperature=0.2,
        ),
    )

    if not response.text:
        raise RuntimeError("Model returned an empty response.")

    return InvestmentMemo.model_validate_json(response.text)
