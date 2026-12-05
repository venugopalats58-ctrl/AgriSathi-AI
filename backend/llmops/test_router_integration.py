
from backend.ai_engine.model_router import route_question


print("Testing real AgriSathi AI integration...")

try:
    result = route_question(
        question="What are some safe ways to improve soil health?",
        language="English",
        topic="soil_management",
    )

    print("\nAI ANSWER:")
    print(result["answer"])

    print("\nMODEL:", result["model_used"])
    print("PROVIDER:", result["provider"])
    print("REQUEST ID:", result["request_id"])

    assert result["answer"]
    assert result["request_id"]

    print("\nREAL AI INTEGRATION TEST PASSED.")

except Exception as error:
    print("\nINTEGRATION TEST FAILED:")
    print(error)
    raise
