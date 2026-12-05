
from backend.llmops.logger import log_ai_request


request_id = log_ai_request(
    agent="crop_advisor",
    topic="crop_recommendation",
    provider="google_gemini",
    model="gemini-3.5-flash-lite",
    latency_ms=1250,
    status="success",
    input_tokens=100,
    output_tokens=200,
    total_tokens=300,
    estimated_cost=None,
)

print("LLMOps logger test completed.")
print("Request ID:", request_id)
