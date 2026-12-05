
import re

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session
from sqlalchemy import or_
from sqlalchemy.exc import IntegrityError

from backend.database.db import get_db
from backend.database.models import User
from backend.authentication.security import (
    hash_password,
    validate_password
)

router = APIRouter(
    prefix="/auth",
    tags=["Authentication"]
)


# Registration input
class RegisterRequest(BaseModel):
    full_name: str
    email: str | None = None
    phone: str | None = None
    password: str
    preferred_language: str = "Kannada"
    state: str = "Karnataka"
    district: str | None = None
    village: str | None = None


# Farmer registration endpoint
@router.post("/register", status_code=201)
def register_farmer(
    data: RegisterRequest,
    db: Session = Depends(get_db)
):

    full_name = data.full_name.strip()
    email = data.email.strip().lower() if data.email else None
    phone = data.phone.strip() if data.phone else None

    # Validate name
    if len(full_name) < 2:
        raise HTTPException(
            status_code=400,
            detail="Please enter a valid full name."
        )

    # Require at least email or phone
    if not email and not phone:
        raise HTTPException(
            status_code=400,
            detail="Email or phone number is required."
        )

    # Validate email
    if email and not re.fullmatch(
        r"[^@\s]+@[^@\s]+\.[^@\s]+",
        email
    ):
        raise HTTPException(
            status_code=400,
            detail="Invalid email address."
        )

    # Validate phone
    if phone and not re.fullmatch(r"\+?[0-9]{7,15}", phone):
        raise HTTPException(
            status_code=400,
            detail="Invalid phone number."
        )

    # Validate password
    if not validate_password(data.password):
        raise HTTPException(
            status_code=400,
            detail=(
                "Password must contain at least 8 characters, "
                "one uppercase letter, one lowercase letter "
                "and one number."
            )
        )

    # Check duplicate email or phone
    conditions = []

    if email:
        conditions.append(User.email == email)

    if phone:
        conditions.append(User.phone == phone)

    existing_user = db.query(User).filter(
        or_(*conditions)
    ).first()

    if existing_user:
        raise HTTPException(
            status_code=409,
            detail="Email or phone number is already registered."
        )

    # Create farmer account
    new_farmer = User(
        full_name=full_name,
        email=email,
        phone=phone,
        password_hash=hash_password(data.password),
        preferred_language=data.preferred_language,
        state=data.state,
        district=data.district,
        village=data.village,
        role="farmer",
        is_active=True,
        is_verified=False
    )

    try:
        db.add(new_farmer)
        db.commit()
        db.refresh(new_farmer)

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Email or phone number is already registered."
        )

    return {
        "message": "Farmer registered successfully.",
        "farmer_id": new_farmer.id,
        "full_name": new_farmer.full_name,
        "verification_status": "pending",
        "next_step": "Upload your agricultural land photographs."
    }
