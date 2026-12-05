
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field

from backend.authentication.dependencies import get_current_farmer
from backend.ai_engine.model_router import route_question
from backend.agriculture.soil_advisor.advisor import build_soil_advisory


router = APIRouter(
    prefix="/farmer/soil-advisory",
    tags=["Soil Health & Fertilizer Advisory"]
)


class SoilProblem(BaseModel):
    crop: str = Field(min_length=2, max_length=100)
    soil_type: str = Field(min_length=2, max_length=100)
    land_area: str = Field(min_length=1, max_length=100)
    symptoms: str = Field(default="", max_length=1000)
    soil_ph: str = Field(default="Unknown", max_length=20)
    language: str = "Kannada"


@router.post("/ask")
def ask_soil_advisory(
    data: SoilProblem,
    current_farmer=Depends(get_current_farmer)
):
    try:
        prompt = build_soil_advisory(
            crop=data.crop,
            soil_type=data.soil_type,
            land_area=data.land_area,
            symptoms=data.symptoms,
            soil_ph=data.soil_ph,
            language=data.language
        )

        result = route_question(
            question=prompt,
            language=data.language,
            topic="soil_management"
        )

        return {
            "success": True,
            "farmer_id": current_farmer.id,
            "crop": data.crop,
            "soil_type": data.soil_type,
            "answer": result["answer"],
            "model_used": result["model_used"]
        }

    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Unable to generate soil advisory."
        )
