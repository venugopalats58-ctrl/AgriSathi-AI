
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from backend.database.db import get_db
from backend.database.models import Farm, LandPhoto, AgriculturalRequest
from backend.authentication.dependencies import get_current_farmer

router = APIRouter(
    prefix="/farmer",
    tags=["Farmer Dashboard"]
)


@router.get("/dashboard")
def farmer_dashboard(
    farmer=Depends(get_current_farmer),
    db: Session = Depends(get_db)
):
    farms = db.query(Farm).filter(
        Farm.user_id == farmer.id
    ).all()

    farm_details = []

    for farm in farms:
        photos = db.query(LandPhoto).filter(
            LandPhoto.farm_id == farm.id
        ).all()

        farm_details.append({
            "farm_id": farm.id,
            "farm_name": farm.farm_name,
            "land_area": farm.land_area,
            "land_unit": farm.land_unit,
            "soil_type": farm.soil_type,
            "main_crops": farm.main_crops,
            "irrigation_type": farm.irrigation_type,
            "photos": [
                {
                    "photo_id": photo.id,
                    "status": photo.verification_status,
                    "remarks": photo.admin_remarks
                }
                for photo in photos
            ]
        })

    requests = db.query(AgriculturalRequest).filter(
        AgriculturalRequest.user_id == farmer.id
    ).order_by(
        AgriculturalRequest.created_at.desc()
    ).limit(10).all()

    return {
        "farmer": {
            "id": farmer.id,
            "full_name": farmer.full_name,
            "email": farmer.email,
            "phone": farmer.phone,
            "preferred_language": farmer.preferred_language,
            "district": farmer.district,
            "village": farmer.village,
            "is_verified": farmer.is_verified
        },
        "total_farms": len(farms),
        "farms": farm_details,
        "recent_requests": [
            {
                "request_id": request.id,
                "question": request.question,
                "status": request.status,
                "created_at": request.created_at.isoformat()
            }
            for request in requests
        ]
    }
