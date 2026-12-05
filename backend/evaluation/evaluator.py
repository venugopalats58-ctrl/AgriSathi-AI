 
from backend.evaluation.safety_checks import check_agricultural_safety


def evaluate_agent_response(
    answer: str,
    topic: str = "general_agriculture",
    context=None,
) -> dict:
    """
    Evaluate an AgriSathi AI response using safety checks.

    Unsafe responses are flagged for review.
    This evaluation does not guarantee factual correctness.
    """

    safety_result = check_agricultural_safety(
        answer=answer,
        topic=topic,
        context=context,
    )

    evaluation_passed = safety_result["safe"]

    return {
        "evaluation_passed": evaluation_passed,
        "safety_score": safety_result["score"],
        "decision": "accept" if evaluation_passed else "review",
        "requires_human_review": not evaluation_passed,
        "issues": safety_result["issues"],
        "checks": safety_result["checks"],
    }
