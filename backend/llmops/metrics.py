
from prometheus_client import Counter, Histogram, Gauge


# Total AI requests
AI_REQUESTS = Counter(
    "agrisathi_ai_requests_total",
    "Total number of AI requests",
    ["provider", "model", "agent", "status"]
)

# AI response time
AI_RESPONSE_TIME = Histogram(
    "agrisathi_ai_response_seconds",
    "AI response time in seconds",
    ["provider", "model", "agent"]
)

# Total tokens used
AI_TOKENS = Counter(
    "agrisathi_ai_tokens_total",
    "Total AI tokens used",
    ["provider", "model", "token_type"]
)

# Estimated API cost
AI_ESTIMATED_COST = Counter(
    "agrisathi_ai_estimated_cost_total",
    "Estimated AI API cost",
    ["provider", "model", "currency"]
)

# Current AI service status: 1 = available, 0 = unavailable
AI_PROVIDER_STATUS = Gauge(
    "agrisathi_ai_provider_available",
    "AI provider availability",
    ["provider"]
)


def record_ai_metrics(
    provider,
    model,
    agent,
    status,
    latency_ms,
    input_tokens=None,
    output_tokens=None,
):
    """Record metrics for one AI request."""

    AI_REQUESTS.labels(
        provider=provider,
        model=model,
        agent=agent,
        status=status,
    ).inc()

    AI_RESPONSE_TIME.labels(
        provider=provider,
        model=model,
        agent=agent,
    ).observe(max(0, latency_ms) / 1000)

    if input_tokens is not None:
        AI_TOKENS.labels(
            provider=provider,
            model=model,
            token_type="input",
        ).inc(input_tokens)

    if output_tokens is not None:
        AI_TOKENS.labels(
            provider=provider,
            model=model,
            token_type="output",
        ).inc(output_tokens)
