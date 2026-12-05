
from fastapi import Depends, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from jose import jwt, JWTError
from sqlalchemy.orm import Session
import os

from backend.database.db import get_db
from backend.database.models import User

security = HTTPBearer()

SECRET_KEY = os.getenv("AGRISATHI_SECRET_KEY")
ALGORITHM = "HS256"


def get_current_farmer(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
):
    if not SECRET_KEY:
        raise HTTPException(
            status_code=500,
            detail="Authentication secret is not configured."
        )

    token = credentials.credentials

    try:
        payload = jwt.decode(
            token,
            SECRET_KEY,
            algorithms=[ALGORITHM]
        )

        farmer_id = payload.get("sub")

        if farmer_id is None:
            raise HTTPException(
                status_code=401,
                detail="Invalid authentication token."
            )

        farmer_id = int(farmer_id)

    except (JWTError, ValueError, TypeError):
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired authentication token."
        )

    farmer = db.query(User).filter(
        User.id == farmer_id,
        User.is_active == True
    ).first()

    if not farmer:
       raise HTTPException(
          status_code=401,
          detail="Farmer account not found or inactive."
       )

    # Allow only farmer accounts to access farmer endpoints
    if farmer.role != "farmer":
        raise HTTPException(
            status_code=403,
            detail="Access denied. Farmer account required."
        )

    return farmer
