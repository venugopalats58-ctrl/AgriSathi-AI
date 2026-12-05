
from backend.ai_engine.task_router import route_agriculture_task
from backend.evaluation.evaluator import evaluate_agent_response


SUPPORTED_LANGUAGES = [
    "Kannada",
    "English",
    "Telugu",
    "Tamil",
    "Hindi",
]

SAFE_REVIEW_MESSAGES = {
    "English": (
        "I could not safely verify the generated advice. "
        "To protect your crops, please consult your local agriculture "
        "officer or Krishi Vigyan Kendra (KVK) before taking action."
    ),
    "Kannada": (
        "ರಚಿಸಲಾದ ಸಲಹೆಯನ್ನು ಸುರಕ್ಷಿತವಾಗಿ ಪರಿಶೀಲಿಸಲು ಸಾಧ್ಯವಾಗಲಿಲ್ಲ. "
        "ಯಾವುದೇ ಕ್ರಮ ಕೈಗೊಳ್ಳುವ ಮೊದಲು ಸ್ಥಳೀಯ ಕೃಷಿ ಅಧಿಕಾರಿ ಅಥವಾ "
        "ಕೃಷಿ ವಿಜ್ಞಾನ ಕೇಂದ್ರವನ್ನು ಸಂಪರ್ಕಿಸಿ."
    ),
    "Telugu": (
        "రూపొందించిన సలహాను సురక్షితంగా నిర్ధారించలేకపోయాము. "
        "ఏ చర్య తీసుకునే ముందు స్థానిక వ్యవసాయ అధికారిని సంప్రదించండి."
    ),
    "Tamil": (
        "உருவாக்கப்பட்ட ஆலோசனையை பாதுகாப்பாக சரிபார்க்க முடியவில்லை. "
        "எந்த நடவடிக்கையும் எடுப்பதற்கு முன் உள்ளூர் வேளாண்மை அதிகாரியை அணுகவும்."
    ),
    "Hindi": (
        "तैयार की गई सलाह की सुरक्षित पुष्टि नहीं हो सकी। "
        "कोई कदम उठाने से पहले स्थानीय कृषि अधिकारी से संपर्क करें।"
    ),
}


def process_agriculture_question(
    question: str,
    language: str = "Kannada",
):
    if not isinstance(question, str):
        raise ValueError("Please enter a valid question.")

    question = question.strip()

    if not question:
        raise ValueError("Please enter an agricultural question.")

    if len(question) > 3000:
        raise ValueError("Question is too long. Maximum 3000 characters.")

    if language not in SUPPORTED_LANGUAGES:
        language = "Kannada"

    # 1. Understand and route the farmer's question.
    result = route_agriculture_task(
        question=question,
        language=language,
    )

    # 2. Evaluate the generated answer.
    evaluation = evaluate_agent_response(
        answer=result["answer"],
        topic=result["task"],
        context=result.get("context"),
    )

    # 3. Block unsafe generated answers.
    if evaluation["evaluation_passed"]:
        final_answer = result["answer"]
    else:
        final_answer = SAFE_REVIEW_MESSAGES[language]

    # 4. Return the safe answer and evaluation information.
    return {
        "question": question,
        "language": language,
        "topic": result["task"],
        "answer": final_answer,
        "model_used": result["model_used"],
        "provider": result["provider"],
        "request_id": result.get("request_id"),
        "evaluation_passed": evaluation["evaluation_passed"],
        "safety_score": evaluation["safety_score"],
        "decision": evaluation["decision"],
        "requires_human_review": evaluation["requires_human_review"],
        "evaluation_issues": evaluation["issues"],
    }
