
import json
import logging
import re
import time

from backend.ai_engine.gemini_client import (
    ask_gemini_with_usage,
    GEMINI_MODEL,
)

from backend.llmops.logger import log_ai_request
from backend.llmops.metrics import record_ai_metrics
from backend.llmops.tracing import trace_ai_request


logger = logging.getLogger(__name__)

PROVIDER = "google_gemini"

SUPPORTED_TASKS = {
    "pest_management",
    "crop_health",
    "soil_management",
    "irrigation",
    "fertilizer",
    "crop_recommendation",
    "weather",
    "market_prices",
    "government_schemes",
    "general_agriculture",
}


def build_task_prompt(question: str) -> str:
    """Build a structured intent-extraction prompt."""

    return f"""
You are the task understanding engine of AgriSathi AI,
an agricultural assistant for Indian farmers.

Understand the farmer's question and extract its intent.

Farmer question:
{question}

Choose exactly one task from this list:

- pest_management
- crop_health
- soil_management
- irrigation
- fertilizer
- crop_recommendation
- weather
- market_prices
- government_schemes
- general_agriculture

Extract only information explicitly provided by the farmer.

Return ONLY valid JSON using this structure:

{{
    "task": "market_prices",
    "crop": null,
    "symptoms": null,
    "soil_type": null,
    "location": null,
    "district": null,
    "state": null,
    "commodity": null,
    "needs_live_data": true,
    "missing_information": [],
    "confidence": 0.95
}}

Rules:

1. Never invent a location, crop or other information.
2. Use null when information is not provided.
3. For market_prices, identify the commodity.
4. For weather, identify the requested location.
5. For pest_management and crop_health, extract symptoms.
6. For soil_management, extract soil type if mentioned.
7. Set needs_live_data to true for weather and market_prices.
8. Set needs_live_data to false for other tasks.
9. Use confidence between 0 and 1.
10. If the question is not clearly agricultural, use
    general_agriculture.
11. Return JSON only. Do not add explanations or Markdown.
"""


def _clean_json_response(response: str) -> dict:
    """Extract and validate JSON returned by Gemini."""

    if not isinstance(response, str) or not response.strip():
        raise ValueError("Gemini returned an empty task response.")

    cleaned = response.strip()

    # Remove optional Markdown code fences.
    cleaned = re.sub(
        r"^```(?:json)?\s*",
        "",
        cleaned,
        flags=re.IGNORECASE,
    )
    cleaned = re.sub(r"\s*```$", "", cleaned)

    start = cleaned.find("{")
    end = cleaned.rfind("}")

    if start == -1 or end == -1:
        raise ValueError("No JSON object found in Gemini response.")

    data = json.loads(cleaned[start:end + 1])

    if not isinstance(data, dict):
        raise ValueError("Task response must be a JSON object.")

    return data


def _normalize_task(data: dict) -> dict:
    """Validate and normalize extracted task information."""

    task = data.get("task")

    if task not in SUPPORTED_TASKS:
        task = "general_agriculture"

    def clean_value(value):
        if not isinstance(value, str):
            return None

        value = value.strip()

        return value if value else None

    missing = data.get("missing_information", [])

    if not isinstance(missing, list):
        missing = []

    confidence = data.get("confidence", 0)

    try:
        confidence = float(confidence)
    except (TypeError, ValueError):
        confidence = 0.0

    confidence = max(0.0, min(1.0, confidence))

    return {
        "task": task,
        "crop": clean_value(data.get("crop")),
        "symptoms": clean_value(data.get("symptoms")),
        "soil_type": clean_value(data.get("soil_type")),
        "location": clean_value(data.get("location")),
        "district": clean_value(data.get("district")),
        "state": clean_value(data.get("state")),
        "commodity": clean_value(data.get("commodity")),
        "needs_live_data": (
            task in {"weather", "market_prices"}
            and data.get("needs_live_data") is True
        ),
        "missing_information": [
            item.strip()
            for item in missing
            if isinstance(item, str) and item.strip()
        ],
        "confidence": confidence,
    }


def understand_farmer_task(question: str) -> dict:
    """
    Understand the farmer's intent using Gemini.

    This function extracts task information only.
    It does not execute agriculture services yet.
    """

    if not isinstance(question, str) or not question.strip():
        raise ValueError("Please enter a valid farmer question.")

    if len(question.strip()) > 3000:
        raise ValueError("Question cannot exceed 3000 characters.")

    start_time = time.perf_counter()

    try:
        with trace_ai_request(
            agent="task_understanding",
            topic="intent_extraction",
            provider_name=PROVIDER,
            model=GEMINI_MODEL,
        ):
            result = ask_gemini_with_usage(
                prompt=build_task_prompt(question.strip()),
                language="English",
            )

        latency_ms = (time.perf_counter() - start_time) * 1000

        input_tokens = result["input_tokens"]
        output_tokens = result["output_tokens"]
        total_tokens = result["total_tokens"]

        task_data = _normalize_task(
            _clean_json_response(result["answer"])
        )

        try:
            log_ai_request(
                agent="task_understanding",
                topic=task_data["task"],
                provider=PROVIDER,
                model=GEMINI_MODEL,
                latency_ms=latency_ms,
                status="success",
                input_tokens=input_tokens,
                output_tokens=output_tokens,
                total_tokens=total_tokens,
                estimated_cost=None,
            )
        except Exception:
            logger.exception("Task understanding log failed")

        try:
            record_ai_metrics(
                provider=PROVIDER,
                model=GEMINI_MODEL,
                agent="task_understanding",
                status="success",
                latency_ms=latency_ms,
                input_tokens=input_tokens,
                output_tokens=output_tokens,
            )
        except Exception:
            logger.exception("Task understanding metrics failed")

        return task_data

    except Exception as error:
        latency_ms = (time.perf_counter() - start_time) * 1000

        try:
            log_ai_request(
                agent="task_understanding",
                topic="intent_extraction",
                provider=PROVIDER,
                model=GEMINI_MODEL,
                latency_ms=latency_ms,
                status="failure",
                error=error,
            )
        except Exception:
            logger.exception("Task understanding failure log failed")

        try:
            record_ai_metrics(
                provider=PROVIDER,
                model=GEMINI_MODEL,
                agent="task_understanding",
                status="failure",
                latency_ms=latency_ms,
            )
        except Exception:
            logger.exception("Task understanding failure metrics failed")

        raise RuntimeError(
            f"Unable to understand farmer task: {error}"
        ) from error
