
from contextlib import contextmanager

from opentelemetry import trace
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import (
    SimpleSpanProcessor,
    ConsoleSpanExporter,
)
from opentelemetry.trace import Status, StatusCode


# Configure the AgriSathi tracing service
provider = TracerProvider(
    resource=Resource.create({
        "service.name": "agrisathi-ai"
    })
)

# Print completed traces in the terminal
provider.add_span_processor(
    SimpleSpanProcessor(ConsoleSpanExporter())
)

trace.set_tracer_provider(provider)

tracer = trace.get_tracer("agrisathi.llmops")


@contextmanager
def trace_ai_request(
    agent="general",
    topic="general_agriculture",
    provider_name="unknown",
    model="unknown",
):
    """
    Trace one AI request and record errors if they occur.
    """

    with tracer.start_as_current_span("agrisathi_ai_request") as span:

        span.set_attribute("ai.agent", agent)
        span.set_attribute("ai.topic", topic)
        span.set_attribute("ai.provider", provider_name)
        span.set_attribute("ai.model", model)

        try:
            yield span

        except Exception as error:
            span.record_exception(error)
            span.set_status(
                Status(StatusCode.ERROR, str(error))
            )
            raise
