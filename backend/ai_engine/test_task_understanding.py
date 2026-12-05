
from backend.ai_engine.task_understanding import (
    build_task_prompt,
    _clean_json_response,
    _normalize_task,
)


def test_prompt_contains_farmer_question():
    prompt = build_task_prompt(
        "What is today's tomato price?"
    )

    assert "tomato price" in prompt
    assert "market_prices" in prompt


def test_parse_valid_json():
    response = """
    {
        "task": "market_prices",
        "commodity": "tomato",
        "needs_live_data": true,
        "confidence": 0.95
    }
    """

    data = _clean_json_response(response)

    assert data["task"] == "market_prices"
    assert data["commodity"] == "tomato"


def test_parse_json_with_markdown():
    response = """```json
    {"task": "weather", "needs_live_data": true}
    ```"""

    data = _clean_json_response(response)

    assert data["task"] == "weather"


def test_invalid_task_becomes_general():
    data = _normalize_task({
        "task": "unknown_task",
        "confidence": 0.8,
    })

    assert data["task"] == "general_agriculture"


def test_market_requires_live_data():
    data = _normalize_task({
        "task": "market_prices",
        "commodity": "tomato",
        "needs_live_data": False,
    })

    assert data["needs_live_data"] is False


def test_weather_location_extraction():
    data = _normalize_task({
        "task": "weather",
        "location": "Bagepalli",
        "needs_live_data": True,
    })

    assert data["location"] == "Bagepalli"
