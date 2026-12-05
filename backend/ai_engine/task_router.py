
import json
import logging

from backend.ai_engine.task_understanding import (
    understand_farmer_task,
)

from backend.ai_engine.model_router import route_question

from backend.agriculture.pest_advisor.advisor import (
    get_crop_advice,
)

from backend.agriculture.soil_advisor.advisor import (
    build_soil_advisory,
)

from backend.agriculture.weather.weather_service import (
    get_weather,
)

from backend.agriculture.market_prices.market_service import (
    get_market_prices,
)

from backend.agriculture.government_schemes.advisor import (
    build_scheme_advisory,
)


logger = logging.getLogger(__name__)


def serialize_context(data) -> str:
    """Convert service data into readable JSON."""
    return json.dumps(
        data,
        ensure_ascii=False,
        indent=2,
        default=str,
    )


def build_agent_context(
    question: str,
    task_data: dict,
    language: str,
) -> str:
    """Select and execute the appropriate agriculture service."""

    task = task_data["task"]

    crop = task_data.get("crop")
    symptoms = task_data.get("symptoms")
    soil_type = task_data.get("soil_type")
    location = task_data.get("location")
    district = task_data.get("district")
    state = task_data.get("state")
    commodity = task_data.get("commodity")

    # 1. Pest management and crop health
    if task in {"pest_management", "crop_health"}:

        if not crop or not symptoms:
            return (
                "TASK: Crop health or pest management.\n"
                "The farmer has not provided all necessary details.\n"
                f"Missing information: {serialize_context(task_data['missing_information'])}\n"
                "Ask the farmer for the crop name and visible symptoms. "
                "Do not guess the disease or prescribe chemicals."
            )

        advisory_prompt = get_crop_advice(
            crop=crop,
            symptoms=symptoms,
            location=location or "India",
        )

        return (
            f"FARMER QUESTION:\n{question}\n\n"
            f"EXISTING CROP ADVISOR INSTRUCTIONS:\n{advisory_prompt}"
        )

    # 2. Soil management
    if task == "soil_management":

        if not crop or not soil_type:
            return (
                "TASK: Soil management.\n"
                "Ask the farmer for the crop name and soil type "
                "before preparing a detailed soil advisory."
            )

        advisory_prompt = build_soil_advisory(
            crop=crop,
            soil_type=soil_type,
            land_area="Not provided",
            symptoms=symptoms or "",
            soil_ph="Unknown",
            language=language,
        )

        return (
            f"FARMER QUESTION:\n{question}\n\n"
            f"EXISTING SOIL ADVISOR INSTRUCTIONS:\n{advisory_prompt}"
        )

    # 3. Weather: obtain real data first
    if task == "weather":

        if not location:
            return (
                "TASK: Weather information.\n"
                "The farmer has not provided a location. "
                "Ask for their village, town or district. "
                "Do not invent weather information."
            )

        try:
            weather_data = get_weather(location)
        except Exception as error:
            logger.exception("Weather service failed")
            raise RuntimeError(
                "Live weather information is temporarily unavailable. "
                "Please try again later."
            ) from error

        return (
            f"FARMER QUESTION:\n{question}\n\n"
            "VERIFIED WEATHER SERVICE DATA:\n"
            f"{serialize_context(weather_data)}\n\n"
            "Explain the supplied weather information. "
            "Do not invent weather measurements or forecasts."
        )

    # 4. Market prices: obtain real AGMARKNET data first
    if task == "market_prices":

        if not commodity or not state or not district:
            return (
                "TASK: Agricultural market prices.\n"
                "Ask for any missing commodity, state or district. "
                "Do not invent market prices."
            )

        try:
            market_data = get_market_prices(
                commodity=commodity,
                state=state,
                district=district,
            )
        except Exception as error:
            logger.exception("Market price service failed")
            raise RuntimeError(
                "Live market price information is unavailable. "
                "Please try again later."
            ) from error

        return (
            f"FARMER QUESTION:\n{question}\n\n"
            "VERIFIED AGMARKNET SERVICE DATA:\n"
            f"{serialize_context(market_data)}\n\n"
            "Explain the supplied market data. "
            "Do not invent prices or guarantee a selling price."
        )

    # 5. Government schemes
    if task == "government_schemes":

        if not state or not crop:
            return (
                "TASK: Government agricultural schemes.\n"
                "Ask the farmer for their state and crop "
                "before checking relevant scheme information."
            )

        scheme_prompt = build_scheme_advisory(
            state=state,
            district=district or "Not provided",
            crop=crop,
            land_area="Not provided",
            farmer_question=question,
            language=language,
        )

        return (
            f"FARMER QUESTION:\n{question}\n\n"
            f"EXISTING SCHEME ADVISOR INSTRUCTIONS:\n{scheme_prompt}"
        )

    # 6. Other agriculture tasks
    task_instructions = {
        "irrigation": (
            "Provide safe irrigation guidance. Consider crop stage, "
            "soil type, water availability and local conditions. "
            "Ask for missing details when needed."
        ),
        "fertilizer": (
            "Provide responsible fertilizer guidance. "
            "Do not invent fertilizer doses. Recommend soil testing "
            "before specific nutrient recommendations."
        ),
        "crop_recommendation": (
            "Help select suitable crops based on location, soil, "
            "water availability, season and farmer requirements. "
            "Ask for missing information."
        ),
        "general_agriculture": (
            "Answer the farmer's agricultural question clearly "
            "and safely."
        ),
    }

    instruction = task_instructions.get(
        task,
        task_instructions["general_agriculture"],
    )

    return (
        f"FARMER QUESTION:\n{question}\n\n"
        f"SELECTED TASK: {task}\n\n"
        f"TASK INSTRUCTIONS:\n{instruction}"
    )


def route_agriculture_task(
    question: str,
    language: str = "Kannada",
) -> dict:
    """
    Understand the farmer's task, execute the correct
    agriculture service and generate a Gemini response.
    """

    # Step 1: Understand the farmer's intention.
    task_data = understand_farmer_task(question)

    task = task_data["task"]

    # Step 2: Select and execute the agriculture service.
    agent_context = build_agent_context(
        question=question,
        task_data=task_data,
        language=language,
    )

    # Step 3: Generate the final response using Gemini.
    result = route_question(
        question=agent_context,
        language=language,
        topic=task,
    )

    # Step 4: Return the answer and routing information.
    return {
        "answer": result["answer"],
        "task": task,
        "task_data": task_data,
        "model_used": result["model_used"],
        "provider": result["provider"],
        "request_id": result.get("request_id"),
    }
