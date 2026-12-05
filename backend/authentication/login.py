
import os
from datetime import datetime, timedelta, timezone

from jose import jwt
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
from sqlalchemy import or_

from backend.database.db import get_db
from backend.database.models import User
from backend.authentication.security import verify_password

router = APIRouter(
    prefix="/auth",
    tags=["Authentication"]
)

SECRET_KEY = os.getenv("AGRISATHI_SECRET_KEY")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60


class LoginRequest(BaseModel):
    identifier: str = Field(..., min_length=3)
    password: str = Field(..., min_length=1)


def create_access_token(user_id: int):
    if not SECRET_KEY:
        raise HTTPException(
            status_code=500,
            detail="Authentication secret is not configured."
        )

    expire = datetime.now(timezone.utc) + timedelta(
        minutes=ACCESS_TOKEN_EXPIRE_MINUTES
    )

    payload = {
        "sub": str(user_id),
        "exp": expire
    }

    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)


@router.post("/login")
def farmer_login(
    data: LoginRequest,
    db: Session = Depends(get_db)
):
    farmer = db.query(User).filter(
        or_(
            User.email == data.identifier,
            User.phone == data.identifier
        )
    ).first()

    if not farmer or not verify_password(
        data.password,
        farmer.password_hash
    ):
        raise HTTPException(
            status_code=401,
            detail="Invalid email/phone or password."
        )

    if not farmer.is_active:
        raise HTTPException(
            status_code=403,
            detail="Your account is inactive."
        )

    access_token = create_access_token(farmer.id)

    return {
        "message": "Login successful.",
        "access_token": access_token,
        "token_type": "bearer",
        "expires_in_minutes": ACCESS_TOKEN_EXPIRE_MINUTES,
        "farmer": {
            "id": farmer.id,
            "full_name": farmer.full_name,
            "email": farmer.email,
            "phone": farmer.phone,
            "preferred_language": farmer.preferred_language,
            "is_verified": farmer.is_verified
        }
    }
