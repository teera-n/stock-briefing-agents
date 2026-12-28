from __future__ import annotations

import os
import re
import time
import uuid
from datetime import datetime
from typing import List, Literal, Optional
from zoneinfo import ZoneInfo

from dotenv import load_dotenv
from google import genai
from google.genai import types
from pydantic import BaseModel, Field, field_validator

load_dotenv()

ICT = ZoneInfo("Asia/Bangkok")
NY_TZ = ZoneInfo("America/New_York")


def _candidate_models() -> List[str]:
    primary = _model_name()
    env_fallbacks = [
        m.strip()
        for m in os.getenv("GEMINI_FALLBACK_MODELS", "").split(",")
        if m.strip()
    ]
    defaults = [
        os.getenv("GEMINI_MODEL", "").strip(),
        "gemini-3.5-flash-lite",
        "gemini-2.5-flash",
        "gemini-2.5-flash-lite",
    ]
    seen: List[str] = []
    for m in [primary, *env_fallbacks, *defaults]:
        if m and m not in seen:
            seen.append(m)
    return seen


def _generate_with_retry(client, contents, config=None, retries_per_model: int = 2):
    last_err: Optional[Exception] = None
    for model_name in _candidate_models():
        for attempt in range(retries_per_model):
            try:
                kwargs = {"model": model_name, "contents": contents}
                if config is not None:
                    kwargs["config"] = config
                return client.models.generate_content(**kwargs)
            except Exception as e:
                last_err = e
                msg = str(e).upper()
                if "404" in msg or "NOT_FOUND" in msg:
                    break
                is_transient = any(
                    k in msg
                    for k in ("503", "UNAVAILABLE", "429", "RESOURCE_EXHAUSTED", "OVERLOADED", "504", "DEADLINE")
                )
                if is_transient:
                    if attempt < retries_per_model - 1:
                        time.sleep(1.5 * (attempt + 1))
                        continue
                    break
                raise
    raise last_err if last_err else RuntimeError("All Gemini models failed")


class ParsedTransaction(BaseModel):
    date: str = Field(..., description="Trade date in YYYY-MM-DD (CE)")
    time: str = Field(default="", description="Trade time in HH:MM:SS (if available)")
    ict_datetime: str = Field(
        default="",
        description="Timestamp shown in Dime! app (Thailand ICT) in YYYY-MM-DD HH:MM:SS if available",
    )
    ticker: str = Field(..., description="Exact stock ticker shown on screen, e.g., NVDA, GOOGL, AMZN, META, TSM")
    action: Literal["BUY", "SELL"]
    shares: float = Field(..., description="Number of shares (must be > 0)")
    price: float = Field(..., description="Executed Price in USD (must be > 0)")
    currency: str = Field(default="USD")
    total_amount_usd: Optional[float] = Field(
        default=None,
        description="Total amount in USD if shown on screen (leave null if shown in THB)",
    )
    note: str = Field(default="")

    @field_validator("date")
    @classmethod
    def _validate_date(cls, v: str) -> str:
        s = v.strip()
        datetime.strptime(s, "%Y-%m-%d")
        return s

    @field_validator("time")
    @classmethod
    def _validate_time(cls, v: str) -> str:
        s = (v or "").strip()
        if not s:
            return ""
        datetime.strptime(s, "%H:%M:%S")
        return s

    @field_validator("ticker")
    @classmethod
    def _validate_ticker(cls, v: str) -> str:
        s = v.strip().upper()
        if not re.match(r"^[A-Z0-9.\-]{1,12}$", s):
            raise ValueError(f"Invalid ticker format: {v!r}")
        return s


class TransactionBatch(BaseModel):
    is_portfolio_summary_screen: bool = Field(
        default=False,
        description="True if this screenshot is a portfolio summary screen (My Ports / Assets / Avg Cost) rather than Activity/Order History",
    )
    transactions: List[ParsedTransaction] = Field(default_factory=list)
    warnings: List[str] = Field(default_factory=list)


def convert_ict_to_us_trading_date(ict_datetime_str: str) -> tuple[str, str]:
    """แปลงเวลาไทย (ICT) จากแอป Dime! เป็นวันที่และเวลาของตลาดสหรัฐฯ (America/New_York)"""
    dt_ict = datetime.strptime(ict_datetime_str.strip(), "%Y-%m-%d %H:%M:%S").replace(tzinfo=ICT)
    dt_ny = dt_ict.astimezone(NY_TZ)
    return dt_ny.strftime("%Y-%m-%d"), dt_ny.strftime("%H:%M:%S")


def _get_client() -> genai.Client:
    api_key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
    if not api_key:
        raise RuntimeError("GEMINI_API_KEY not found in .env")
    return genai.Client(api_key=api_key)


def _model_name() -> str:
    return os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")


def _postprocess_batch(batch: TransactionBatch) -> tuple[List[dict], List[str]]:
    warnings = list(batch.warnings)

    if batch.is_portfolio_summary_screen:
        warnings.append(
            "This screenshot is a portfolio summary screen (My Ports / Avg Cost), not Activity/Order History. "
            "Skipped to prevent duplicate holdings — please capture from Activity -> US Stock."
        )
        return [], warnings

    results: List[dict] = []
    for tx in batch.transactions:
        trade_date = tx.date
        trade_time = tx.time

        # ถ้าแอปแสดงเวลาไทย (ICT) ให้แปลงเป็นวันซื้อขายตลาดสหรัฐฯ (America/New_York)
        if not tx.ict_datetime:
            warnings.append(f"{tx.ticker} ({trade_date}): No ICT timestamp in screenshot; date not converted to U.S. market date — please verify.")
        if tx.ict_datetime:
            try:
                trade_date, trade_time = convert_ict_to_us_trading_date(tx.ict_datetime)
            except ValueError:
                warnings.append(f"Unable to parse ICT timestamp ({tx.ict_datetime}); kept original time for {tx.ticker}")

        # ตรวจความสอดคล้องของ shares * price กับ total_amount_usd (ถ้ามี)
        if tx.total_amount_usd is not None and tx.total_amount_usd > 0:
            calc = tx.shares * tx.price
            diff_ratio = abs(calc - tx.total_amount_usd) / tx.total_amount_usd
            if diff_ratio > 0.05:
                warnings.append(
                    f"⚠️ {tx.ticker} ({trade_date}): shares×price (${calc:.2f}) "
                    f"differs from stated total (${tx.total_amount_usd:.2f}) by >5% — please review before confirming"
                )

        results.append(
            {
                "id": f"tx_{uuid.uuid4().hex[:8]}",
                "date": trade_date,
                "time": trade_time,
                "ticker": tx.ticker,
                "action": tx.action,
                "shares": round(float(tx.shares), 7),
                "price": round(float(tx.price), 4),
                "currency": "USD",
                "note": tx.note or "Dime! Import",
            }
        )

    return results, warnings


def parse_transactions_from_image(image_bytes: bytes, mime_type: str = "image/png", hint: str = "") -> tuple[List[dict], List[str]]:
    client = _get_client()
    today_str = datetime.now(ICT).strftime("%Y-%m-%d")

    prompt = (
        f"Today is {today_str} (Thailand ICT).\n"
        "Extract U.S. stock BUY/SELL transactions from this Dime! app screenshot into JSON matching the schema:\n"
        "Strict rules:\n"
        "1. Accept ONLY Activity / Order History screens (completed Buy / Sell orders).\n"
        "   - If this image is a portfolio summary screen (My Ports / Assets / Outstanding Shares / Cost per Share), "
        "set is_portfolio_summary_screen = true and return transactions as an empty list [].\n"
        "2. Keep the exact ticker shown in the image (e.g., keep GOOGL as GOOGL, never change to GOOG).\n"
        "3. Ignore non-trade items: Dividend, Dividend Withholding Tax, SEC Fee, TAF Fee, and Cancelled/Rejected orders.\n"
        "4. Always use Executed Price (USD) for price, never the THB total.\n"
        "5. If a Thailand ICT timestamp is shown (e.g., '16 Jun 2026 - 12:14:27 AM'), convert it to 24-hour format "
        "in ict_datetime (e.g., '2026-06-16 00:14:27'; always convert Buddhist Era years to CE).\n"
        "6. Never guess numbers that are not visible in the screenshot.\n"
    )
    if hint:
        prompt += f"\nAdditional user hint: {hint}\n"

    resp = _generate_with_retry(
        client,
        contents=[
            types.Part.from_bytes(data=image_bytes, mime_type=mime_type),
            prompt,
        ],
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            response_schema=TransactionBatch,
            temperature=0.0,
        ),
    )
    batch = TransactionBatch.model_validate_json(resp.text)
    return _postprocess_batch(batch)


def parse_transactions_from_text(user_text: str) -> tuple[List[dict], List[str]]:
    client = _get_client()
    today_ny = datetime.now(NY_TZ).strftime("%Y-%m-%d")
    today_ict = datetime.now(ICT).strftime("%Y-%m-%d")

    prompt = (
        f"Today is {today_ict} (ICT) / {today_ny} (U.S. market NY).\n"
        "Parse the stock BUY/SELL text below (English or Thai input) into JSON matching the schema:\n"
        "- Support multiple transactions in a single message.\n"
        "- Keep the exact ticker typed by the user (never convert GOOGL to GOOG).\n"
        "- If the user specifies a dollar amount and price (e.g., 'Buy NVDA $500 at $125'), compute shares = 500 / 125 = 4.0 and set total_amount_usd = 500.\n"
        "- If no date is specified, use the current U.S. market date (" + today_ny + ").\n"
        "- Always convert Buddhist Era (BE) years to CE.\n\n"
        f"User text:\n{user_text}"
    )

    resp = _generate_with_retry(
        client,
        contents=prompt,
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            response_schema=TransactionBatch,
            temperature=0.0,
        ),
    )
    batch = TransactionBatch.model_validate_json(resp.text)
    return _postprocess_batch(batch)
