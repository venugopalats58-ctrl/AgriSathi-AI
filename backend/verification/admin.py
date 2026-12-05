
import os
import secrets

from datetime import datetime
from pathlib import Path

from fastapi import APIRouter, Depends, Header, HTTPException
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from backend.database.db import get_db
from backend.database.models import User, Farm, LandPhoto


router = APIRouter(
    prefix="/admin",
    tags=["Admin Verification"]
)


# ==========================================
# 1. ADMIN AUTHENTICATION
# ==========================================

def verify_admin(x_admin_key: str = Header(...)):

    admin_key = os.getenv("AGRISATHI_ADMIN_KEY")

    if not admin_key:
        raise HTTPException(
            status_code=503,
            detail="Admin key is not configured."
        )

    if not secrets.compare_digest(x_admin_key, admin_key):
        raise HTTPException(
            status_code=401,
            detail="Invalid admin key."
        )

    return True


# ==========================================
# 2. GET PENDING LAND VERIFICATIONS
# ==========================================

@router.get("/pending-verifications")
def get_pending_verifications(
    authorized: bool = Depends(verify_admin),
    db: Session = Depends(get_db)
):

    photos = (
        db.query(LandPhoto)
        .filter(LandPhoto.verification_status == "pending")
        .order_by(LandPhoto.uploaded_at.asc())
        .all()
    )

    results = []

    for photo in photos:

        farm = db.query(Farm).filter(
            Farm.id == photo.farm_id
        ).first()

        if not farm:
            continue

        farmer = db.query(User).filter(
            User.id == farm.user_id
        ).first()

        if not farmer:
            continue

        results.append({
            "photo_id": photo.id,
            "farm_id": farm.id,
            "farmer_id": farmer.id,
            "farmer_name": farmer.full_name,
            "farmer_email": farmer.email,
            "farmer_phone": farmer.phone,
            "farm_name": farm.farm_name,
            "land_area": farm.land_area,
            "land_unit": farm.land_unit,
            "soil_type": farm.soil_type,
            "main_crops": farm.main_crops,
            "irrigation_type": farm.irrigation_type,
            "verification_status": photo.verification_status,
            "uploaded_at": photo.uploaded_at.isoformat()
        })

    return {
        "total_pending_photos": len(results),
        "verifications": results
    }


# ==========================================
# 3. VIEW LAND PHOTOGRAPH
# ==========================================

@router.get("/land-photos/{photo_id}/image")
def view_land_photo(
    photo_id: int,
    authorized: bool = Depends(verify_admin),
    db: Session = Depends(get_db)
):

    photo = db.query(LandPhoto).filter(
        LandPhoto.id == photo_id
    ).first()

    if not photo:
        raise HTTPException(
            status_code=404,
            detail="Land photograph not found."
        )

    project_root = Path(__file__).resolve().parents[2]

    file_path = (project_root / photo.file_path).resolve()
    uploads_dir = (project_root / "uploads").resolve()

    if not file_path.is_relative_to(uploads_dir):
        raise HTTPException(
            status_code=403,
            detail="Invalid image path."
        )

    if not file_path.is_file():
        raise HTTPException(
            status_code=404,
            detail="Image file not found."
        )

    return FileResponse(file_path)


# ==========================================
# 4. APPROVE OR REJECT LAND PHOTOGRAPH
# ==========================================

@router.put("/verify/{photo_id}")
def review_land_photo(
    photo_id: int,
    status: str,
    remarks: str = "",
    authorized: bool = Depends(verify_admin),
    db: Session = Depends(get_db)
):

    if status not in ["approved", "rejected"]:
        raise HTTPException(
            status_code=400,
            detail="Status must be approved or rejected."
        )

    if status == "rejected" and not remarks.strip():
        raise HTTPException(
            status_code=400,
            detail="Remarks are required when rejecting a photo."
        )

    photo = db.query(LandPhoto).filter(
        LandPhoto.id == photo_id
    ).first()

    if not photo:
        raise HTTPException(
            status_code=404,
            detail="Land photograph not found."
        )

    if photo.verification_status != "pending":
        raise HTTPException(
            status_code=400,
            detail="This photograph has already been reviewed."
        )

    try:

        photo.verification_status = status
        photo.admin_remarks = remarks.strip() or None
        photo.reviewed_at = datetime.utcnow()

        db.commit()
        db.refresh(photo)

    except Exception:

        db.rollback()

        raise HTTPException(
            status_code=500,
            detail="Could not update verification status."
        )

    return {
        "message": "Land photograph reviewed successfully.",
        "photo_id": photo.id,
        "verification_status": photo.verification_status,
        "admin_remarks": photo.admin_remarks,
        "reviewed_at": photo.reviewed_at.isoformat()
    }
