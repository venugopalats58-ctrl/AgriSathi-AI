
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field

from backend.authentication.dependencies import get_current_farmer
from backend.agriculture.weather.weather_service import get_weather
from backend.ai_engine.model_router import route_question


router = APIRouter(
    prefix="/farmer/weather",
    tags=["Weather & Rainfall Advisory"]
)


class WeatherRequest(BaseModel):
    location: str = Field(min_length=2, max_length=100)
    crop: str = Field(min_length=2, max_length=100)
    language: str = "Kannada"


@router.post("/advisory")
def weather_advisory(
    data: WeatherRequest,
    current_farmer=Depends(get_current_farmer)
):
    try:
        # Fetch actual weather information
        weather = get_weather(data.location)

        # Prepare prompt using actual weather data
        prompt = f"""
You are AgriSathi AI, an agricultural weather advisor.

Farmer's location: {data.location}
Crop: {data.crop}

REAL WEATHER DATA:
{weather}

Give farming advice in simple {data.language}.

Include:

1. Current weather conditions
2. Seven-day rainfall forecast
3. Irrigation recommendations
4. Crop protection precautions
5. Suitable farming activities
6. Weather-related risks

IMPORTANT:
- Use only the weather information provided.
- Do not invent temperature or rainfall values.
- Distinguish forecast information from general advice.
- If rainfall is expected, explain suitable precautions.
- Do not recommend unnecessary irrigation.
- Mention that forecasts can change.
"""

        result = route_question(
            question=prompt,
            language=data.language,
            topic="weather"
        )

        return {
            "success": True,
            "farmer_id": current_farmer.id,
            "location": data.location,
            "crop": data.crop,
            "weather_data": weather,
            "answer": result["answer"],
            "model_used": result["model_used"]
        }

    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))

    except RuntimeError as error:
        raise HTTPException(status_code=503, detail=str(error))

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Unable to generate weather advisory."
        )
