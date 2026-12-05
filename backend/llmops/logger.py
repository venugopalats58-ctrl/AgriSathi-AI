
import json
import logging
import uuid
from datetime import datetime, timezone
from pathlib import Path


# Project root directory
BASE_DIR = Path(__file__).resolve().parents[2]

# Log directory
LOG_DIR = BASE_DIR / "logs"
LOG_DIR.mkdir(parents=True, exist_ok=True)

# Log file
LOG_FILE = LOG_DIR / "llmops.jsonl"


def log_ai_request(
    agent="general",
    topic="general_agriculture",
    provider="unknown",
    model="unknown",
    latency_ms=0,
    status="success",
    input_tokens=None,
    output_tokens=None,
    total_tokens=None,
    estimated_cost=None,
    error=None,
):
    """
    Save AI request information in JSON Lines format.
    Does not save the farmer's original question or answer.
    """

    request_data = {
        "request_id": str(uuid.uuid4()),
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "agent": agent,
        "topic": topic,
        "provider": provider,
        "model": model,
        "latency_ms": round(float(latency_ms), 2),
        "status": status,
        "input_tokens": input_tokens,
        "output_tokens": output_tokens,
        "total_tokens": total_tokens,
        "estimated_cost": estimated_cost,
        "error": str(error)[:500] if error else None,
    }

    try:
        with LOG_FILE.open("a", encoding="utf-8") as file:
            file.write(json.dumps(request_data, ensure_ascii=False) + "\n")

        return request_data["request_id"]

    except OSError:
        logging.exception("Could not save LLMOps log")
        return None
