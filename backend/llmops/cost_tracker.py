
def calculate_token_cost(
    input_tokens=None,
    output_tokens=None,
    input_price_per_million=None,
    output_price_per_million=None,
):
    """
    Calculate estimated API cost.

    Prices must be supplied in the same currency,
    per one million tokens.
    """

    if input_tokens is None or output_tokens is None:
        return None

    if input_price_per_million is None:
        return None

    if output_price_per_million is None:
        return None

    if input_tokens < 0 or output_tokens < 0:
        raise ValueError("Token counts cannot be negative.")

    if input_price_per_million < 0 or output_price_per_million < 0:
        raise ValueError("Token prices cannot be negative.")

    input_cost = (
        input_tokens / 1_000_000
    ) * input_price_per_million

    output_cost = (
        output_tokens / 1_000_000
    ) * output_price_per_million

    return round(input_cost + output_cost, 8)


def get_token_summary(input_tokens, output_tokens):
    """Return a summary of token usage."""

    if input_tokens is None or output_tokens is None:
        return {
            "input_tokens": None,
            "output_tokens": None,
            "total_tokens": None,
        }

    return {
        "input_tokens": input_tokens,
        "output_tokens": output_tokens,
        "total_tokens": input_tokens + output_tokens,
    }
