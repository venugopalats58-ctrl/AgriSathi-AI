
from backend.llmops.metrics import (
    record_ai_metrics,
    AI_REQUESTS,
    AI_RESPONSE_TIME,
)

record_ai_metrics(
    provider="google_gemini",
    model="gemini-3.5-flash-lite",
    agent="crop_advisor",
    status="success",
    latency_ms=1250,
    input_tokens=100,
    output_tokens=200,
)

print("Metrics test completed.")

print(
    "Recorded request:",
    AI_REQUESTS.labels(
        provider="google_gemini",
        model="gemini-3.5-flash-lite",
        agent="crop_advisor",
        status="success",
    )._value.get(),
)

print("Metrics recorded successfully.")
