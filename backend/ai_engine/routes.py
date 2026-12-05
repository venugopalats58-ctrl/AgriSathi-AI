
from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from backend.database.db import get_db
from backend.database.models import AgriculturalRequest
from backend.authentication.dependencies import get_current_farmer
from backend.ai_engine.agent import process_agriculture_question


router = APIRouter(
    prefix="/farmer",
    tags=["Farmer AI Assistant"]
)


SUPPORTED_LANGUAGES = [
    "Kannada",
    "English",
    "Telugu",
    "Tamil",
    "Hindi"
]


class AgricultureQuestion(BaseModel):
    question: str = Field(
        ...,
        min_length=3,
        max_length=3000
    )
    language: str | None = None


@router.post("/ask")
def ask_agriculture_ai(
    data: AgricultureQuestion,
    farmer=Depends(get_current_farmer),
    db: Session = Depends(get_db)
):
    question = data.question.strip()

    if len(question) < 3:
        raise HTTPException(
            status_code=400,
            detail="Please enter a valid agricultural question."
        )

    language = (
        data.language or farmer.preferred_language or "Kannada"
    ).strip()

    if language not in SUPPORTED_LANGUAGES:
        raise HTTPException(
            status_code=400,
            detail=(
                "Unsupported language. Choose Kannada, English, "
                "Telugu, Tamil, or Hindi."
            )
        )

    try:
        result = process_agriculture_question(
            question=question,
            language=language
        )

        new_request = AgriculturalRequest(
            user_id=farmer.id,
            question=question,
            language=result["language"],
            request_type=result["topic"],
            ai_response=result["answer"],
            model_used=result["model_used"],
            status="completed"
        )

        db.add(new_request)
        db.commit()
        db.refresh(new_request)

        return {
            "success": True,
            "request_id": new_request.id,
            "farmer_id": farmer.id,
            "question": question,
            "language": result["language"],
            "answer": result["answer"],
            "model_used": result["model_used"],
            "status": new_request.status,
            "evaluation": {
                "evaluation_passed": result["evaluation_passed"],
                "safety_score": result["safety_score"],
                "decision": result["decision"],
                "requires_human_review": result["requires_human_review"],
                "issues": result["evaluation_issues"]
            }
        }

    except RuntimeError as error:
        db.rollback()
        raise HTTPException(
            status_code=503,
            detail=str(error)
        )

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Unable to process your question. Please try again."
        )


@router.get("/history")
def get_farmer_history(
    limit: int = Query(default=10, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    farmer=Depends(get_current_farmer),
    db: Session = Depends(get_db)
):
    requests = (
        db.query(AgriculturalRequest)
        .filter(AgriculturalRequest.user_id == farmer.id)
        .order_by(AgriculturalRequest.created_at.desc())
        .offset(offset)
        .limit(limit)
        .all()
    )

    total = (
        db.query(AgriculturalRequest)
        .filter(AgriculturalRequest.user_id == farmer.id)
        .count()
    )

    return {
        "success": True,
        "farmer_id": farmer.id,
        "total_requests": total,
        "limit": limit,
        "offset": offset,
        "history": [
            {
                "request_id": item.id,
                "question": item.question,
                "language": item.language,
                "answer": item.ai_response,
                "model_used": item.model_used,
                "status": item.status,
                "created_at": (
                    item.created_at.isoformat()
                    if item.created_at else None
                )
            }
            for item in requests
        ]
    }
