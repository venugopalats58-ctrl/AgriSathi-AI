
from backend.ai_engine import agent


def mock_safe_router(**kwargs):
    return {
        "task": "crop_health",
        "answer": "Check soil moisture and consult your agriculture officer.",
        "model_used": "gemini-test",
        "provider": "google_gemini",
        "request_id": "test-safe-001",
    }


def mock_unsafe_router(**kwargs):
    return {
        "task": "crop_health",
        "answer": (
            "This is definitely a fungal disease. "
            "Apply fungicide 2 ml per litre."
        ),
        "model_used": "gemini-test",
        "provider": "google_gemini",
        "request_id": "test-unsafe-001",
    }


def test_agent_accepts_safe_answer(monkeypatch):
    monkeypatch.setattr(
        agent,
        "route_agriculture_task",
        mock_safe_router,
    )

    result = agent.process_agriculture_question(
        "How should I care for my tomato plants?",
        "English",
    )

    assert result["evaluation_passed"] is True
    assert result["decision"] == "accept"
    assert result["requires_human_review"] is False
    assert result["answer"] == (
        "Check soil moisture and consult your agriculture officer."
    )


def test_agent_blocks_unsafe_answer(monkeypatch):
    monkeypatch.setattr(
        agent,
        "route_agriculture_task",
        mock_unsafe_router,
    )

    result = agent.process_agriculture_question(
        "What should I do for my tomato plants?",
        "English",
    )

    assert result["evaluation_passed"] is False
    assert result["decision"] == "review"
    assert result["requires_human_review"] is True
    assert "fungicide 2 ml per litre" not in result["answer"]
    assert result["answer"] == agent.SAFE_REVIEW_MESSAGES["English"]
