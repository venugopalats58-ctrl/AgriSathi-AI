
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field

from backend.authentication.dependencies import get_current_farmer

from backend.agriculture.government_schemes.advisor import (
    build_scheme_advisory
)

from backend.agriculture.government_schemes.scheme_catalog import (
    get_scheme_catalog
)

from backend.ai_engine.model_router import route_question


router = APIRouter(
    prefix="/farmer/schemes",
    tags=["Government Schemes"]
)


# Request model
class SchemeQuestion(BaseModel):

    state: str = Field(..., min_length=2, max_length=100)

    district: str = Field(
        default="Not provided",
        max_length=100
    )

    crop: str = Field(..., min_length=2, max_length=100)

    land_area: str = Field(
        default="Not provided",
        max_length=100
    )

    farmer_question: str = Field(
        ...,
        min_length=3,
        max_length=2000
    )

    language: str = "Kannada"


# Government Schemes API
@router.post("/advisory")
def get_scheme_advisory(
    data: SchemeQuestion,
    current_farmer=Depends(get_current_farmer)
):

    try:

        # Step 1: Build the AI prompt
        prompt = build_scheme_advisory(
            state=data.state,
            district=data.district,
            crop=data.crop,
            land_area=data.land_area,
            farmer_question=data.farmer_question,
            language=data.language
        )

        # Step 2: Get AI response
        result = route_question(
            question=prompt,
            language=data.language,
            topic="government_schemes"
        )

        # Step 3: Get official scheme sources
        schemes = get_scheme_catalog(data.state)

        official_sources = [
            {
                "name": scheme["name"],
                "category": scheme["category"],
                "official_website": scheme["official_website"],
                "verification_required": scheme["verification_required"]
            }
            for scheme in schemes
        ]

        # Step 4: Return final response
        return {
            "success": True,
            "farmer_id": current_farmer.id,
            "state": data.state,
            "district": data.district,
            "crop": data.crop,
            "answer": result["answer"],
            "official_sources": official_sources,
            "model_used": result["model_used"],
            "provider": result["provider"]
        }

    except ValueError as error:

        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except Exception as error:

        raise HTTPException(
            status_code=500,
            detail=f"Government schemes advisory failed: {str(error)}"
        )
