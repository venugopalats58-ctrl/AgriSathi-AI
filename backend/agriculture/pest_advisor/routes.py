
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field

from backend.authentication.dependencies import get_current_farmer
from backend.ai_engine.model_router import route_question


router = APIRouter(
    prefix="/farmer/crop-advisory",
    tags=["Crop Disease & Pest Advisory"]
)


class CropProblem(BaseModel):
    crop: str = Field(min_length=2, max_length=100)
    symptoms: str = Field(min_length=5, max_length=2000)
    location: str = Field(default="India", max_length=150)
    language: str = "Kannada"


@router.post("/ask")
def ask_crop_advisory(
    data: CropProblem,
    current_farmer=Depends(get_current_farmer)
):
    try:
        prompt = (
            f"Crop: {data.crop}\n"
            f"Symptoms: {data.symptoms}\n"
            f"Location: {data.location}\n\n"
            "Give possible causes, safe immediate actions, "
            "prevention and when to contact an agriculture officer. "
            "Do not claim a confirmed diagnosis without sufficient evidence."
        )

        result = route_question(
            question=prompt,
            language=data.language,
            topic="crop_health"
        )

        return {
            "success": True,
            "farmer_id": current_farmer.id,
            "crop": data.crop,
            "answer": result["answer"],
            "model_used": result["model_used"]
        }

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Unable to generate crop advisory."
        )
