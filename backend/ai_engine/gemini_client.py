
import os

from dotenv import load_dotenv
from google import genai
from google.genai import types


load_dotenv()

GEMINI_MODEL = "gemini-3.5-flash-lite"


def ask_gemini_with_usage(
    prompt: str,
    language: str = "Kannada"
):
    """Generate an answer and return available token usage."""

    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        raise RuntimeError(
            "GEMINI_API_KEY is missing. Check your .env file."
        )

    system_prompt = f"""
You are AgriSathi AI, a helpful agricultural assistant for Indian farmers.

Your responsibilities:

1. Answer questions in simple and understandable {language}.
2. Help with crops, pests, diseases, soil, irrigation,
   fertilizers, weather and government schemes.
3. Give practical and safe agricultural suggestions.
4. Ask follow-up questions when important information is missing.
5. Never invent government scheme details or market prices.
6. Never invent pesticide doses or chemical recommendations.
7. Do not diagnose crop diseases with certainty from text alone.
8. Recommend consulting a local agriculture officer
   when the problem is uncertain.
9. Organize answers into clear steps wherever useful.
10. Answer the farmer's actual question.

Always respond in {language}.
"""

    try:
        client = genai.Client(api_key=api_key)

        response = client.models.generate_content(
            model=GEMINI_MODEL,
            contents=prompt,
            config=types.GenerateContentConfig(
                system_instruction=system_prompt,
                temperature=0.3
            )
        )

        answer = response.text

        if not answer or not answer.strip():
            raise RuntimeError(
                "Gemini returned an empty response."
            )

        usage = getattr(response, "usage_metadata", None)

        input_tokens = (
            getattr(usage, "prompt_token_count", None)
            if usage else None
        )

        output_tokens = (
            getattr(usage, "candidates_token_count", None)
            if usage else None
        )

        total_tokens = (
            getattr(usage, "total_token_count", None)
            if usage else None
        )

        return {
            "answer": answer.strip(),
            "input_tokens": input_tokens,
            "output_tokens": output_tokens,
            "total_tokens": total_tokens,
        }

    except RuntimeError:
        raise

    except Exception as error:
        raise RuntimeError(
            f"Gemini AI generation failed: {error}"
        ) from error


def ask_gemini(
    prompt: str,
    language: str = "Kannada"
) -> str:
    """
    Backward-compatible function for existing project modules.
    """

    result = ask_gemini_with_usage(prompt, language)
    return result["answer"]
