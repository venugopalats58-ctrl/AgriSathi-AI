
from backend.llmops.tracing import trace_ai_request


print("Starting AgriSathi AI tracing test...")

with trace_ai_request(
    agent="crop_advisor",
    topic="crop_recommendation",
    provider_name="google_gemini",
    model="gemini-3.5-flash-lite",
):
    print("AI request is being traced...")
    print("Crop advisor task completed.")

print("Tracing test completed successfully.")
