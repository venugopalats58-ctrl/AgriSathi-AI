
import os
import time
import logging

from backend.ai_engine.gemini_client import (
    ask_gemini_with_usage,
    GEMINI_MODEL,
)

from backend.llmops.logger import log_ai_request
from backend.llmops.metrics import record_ai_metrics
from backend.llmops.tracing import trace_ai_request
from backend.llmops.cost_tracker import calculate_token_cost


logger = logging.getLogger(__name__)

PROVIDER = "google_gemini"
MODEL = GEMINI_MODEL

# Set GEMINI_BILLING_TIER in .env to "free" or "paid".
# Unknown tier means cost is not calculated.
BILLING_TIER = os.getenv(
    "GEMINI_BILLING_TIER",
    "unknown"
).strip().lower()

# Official Gemini 3.5 Flash-Lite Standard paid-tier
# prices in USD per one million tokens.
INPUT_PRICE_PER_MILLION = 0.30
OUTPUT_PRICE_PER_MILLION = 2.50


def get_estimated_cost(input_tokens, output_tokens):
    """Estimate token cost according to the configured billing tier."""

    if BILLING_TIER == "free":
        return 0.0

    if BILLING_TIER == "paid":
        return calculate_token_cost(
            input_tokens=input_tokens,
            output_tokens=output_tokens,
            input_price_per_million=INPUT_PRICE_PER_MILLION,
            output_price_per_million=OUTPUT_PRICE_PER_MILLION,
        )

    return None


def route_question(
    question: str,
    language: str = "Kannada",
    topic: str = "general_agriculture"
):
    """Route a farmer question and monitor the AI request."""

    if not question or not question.strip():
        raise ValueError("Please enter a valid question.")

    prompt = f"""
Detected agriculture topic: {topic}

Farmer's question:
{question}

Instructions:
1. Answer the farmer's actual question.
2. Use simple and understandable {language}.
3. Give practical agricultural guidance.
4. Provide steps wherever useful.
5. Do not invent pesticide doses or chemical recommendations.
6. Do not invent government schemes or market prices.
7. Ask for missing details when necessary.
8. If the problem is uncertain, recommend consulting
   a local agriculture officer.
9. Keep the answer useful for Indian farmers.

The detected topic is only a guide.
If the question belongs to another topic, answer the
actual question correctly.
"""

    start_time = time.perf_counter()

    try:
        with trace_ai_request(
            agent=topic,
            topic=topic,
            provider_name=PROVIDER,
            model=MODEL,
        ):
            result = ask_gemini_with_usage(
                prompt=prompt,
                language=language,
            )

        latency_ms = (time.perf_counter() - start_time) * 1000

        input_tokens = result["input_tokens"]
        output_tokens = result["output_tokens"]
        total_tokens = result["total_tokens"]

        estimated_cost = get_estimated_cost(
            input_tokens,
            output_tokens,
        )

        request_id = None

        # Save request log, including estimated token cost.
        try:
            request_id = log_ai_request(
                agent=topic,
                topic=topic,
                provider=PROVIDER,
                model=MODEL,
                latency_ms=latency_ms,
                status="success",
                input_tokens=input_tokens,
                output_tokens=output_tokens,
                total_tokens=total_tokens,
                estimated_cost=estimated_cost,
            )
        except Exception:
            logger.exception("LLMOps logging failed")

        # Record performance metrics.
        try:
            record_ai_metrics(
                provider=PROVIDER,
                model=MODEL,
                agent=topic,
                status="success",
                latency_ms=latency_ms,
                input_tokens=input_tokens,
                output_tokens=output_tokens,
            )
        except Exception:
            logger.exception("LLMOps metrics recording failed")

        return {
            "answer": result["answer"],
            "model_used": f"gemini/{MODEL}",
            "provider": PROVIDER,
            "request_id": request_id,
            "estimated_cost_usd": estimated_cost,
        }

    except Exception as error:

        latency_ms = (time.perf_counter() - start_time) * 1000

        try:
            log_ai_request(
                agent=topic,
                topic=topic,
                provider=PROVIDER,
                model=MODEL,
                latency_ms=latency_ms,
                status="failure",
                error=error,
            )
        except Exception:
            logger.exception("Failed to save error log")

        try:
            record_ai_metrics(
                provider=PROVIDER,
                model=MODEL,
                agent=topic,
                status="failure",
                latency_ms=latency_ms,
            )
        except Exception:
            logger.exception("Failed to record error metrics")

        raise RuntimeError(
            f"AgriSathi AI request failed: {error}"
        ) from error
