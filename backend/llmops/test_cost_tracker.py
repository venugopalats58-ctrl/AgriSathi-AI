
from backend.llmops.cost_tracker import (
    calculate_token_cost,
    get_token_summary,
)
from backend.ai_engine.model_router import get_estimated_cost


def test_calculate_token_cost():
    cost = calculate_token_cost(
        input_tokens=1_000_000,
        output_tokens=1_000_000,
        input_price_per_million=0.30,
        output_price_per_million=2.50,
    )

    assert cost == 2.80


def test_calculate_zero_token_cost():
    cost = calculate_token_cost(
        input_tokens=0,
        output_tokens=0,
        input_price_per_million=0.30,
        output_price_per_million=2.50,
    )

    assert cost == 0.0


def test_missing_token_data():
    cost = calculate_token_cost(
        input_tokens=None,
        output_tokens=100,
        input_price_per_million=0.30,
        output_price_per_million=2.50,
    )

    assert cost is None


def test_negative_tokens_rejected():
    try:
        calculate_token_cost(
            input_tokens=-10,
            output_tokens=100,
            input_price_per_million=0.30,
            output_price_per_million=2.50,
        )
        assert False, "Negative tokens should be rejected."
    except ValueError:
        assert True


def test_token_summary():
    summary = get_token_summary(100, 200)

    assert summary["input_tokens"] == 100
    assert summary["output_tokens"] == 200
    assert summary["total_tokens"] == 300


def test_unknown_billing_tier_does_not_invent_cost():
    assert get_estimated_cost(100, 200) is None
