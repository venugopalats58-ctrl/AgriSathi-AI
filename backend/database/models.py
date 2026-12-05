
from sqlalchemy import (
    Column,
    Integer,
    String,
    Boolean,
    DateTime,
    Float,
    ForeignKey,
    Text
)
from sqlalchemy.orm import relationship
from datetime import datetime

from backend.database.db import Base


# =====================================
# 1. FARMER USER TABLE
# =====================================

class User(Base):

    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)

    full_name = Column(String(100), nullable=False)

    email = Column(String(150), unique=True, index=True, nullable=True)

    phone = Column(String(20), unique=True, index=True, nullable=True)

    password_hash = Column(String(255), nullable=False)

    preferred_language = Column(String(30), default="Kannada")

    state = Column(String(100), default="Karnataka")

    district = Column(String(100))

    village = Column(String(100))

    role = Column(String(20), default="farmer")

    is_active = Column(Boolean, default=True)

    is_verified = Column(Boolean, default=False)

    created_at = Column(DateTime, default=datetime.utcnow)

    farms = relationship(
        "Farm",
        back_populates="owner",
        cascade="all, delete-orphan"
    )

    requests = relationship(
        "AgriculturalRequest",
        back_populates="farmer",
        cascade="all, delete-orphan"
    )


# =====================================
# 2. FARM DETAILS TABLE
# =====================================

class Farm(Base):

    __tablename__ = "farms"

    id = Column(Integer, primary_key=True, index=True)

    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)

    farm_name = Column(String(100))

    land_area = Column(Float)

    land_unit = Column(String(20), default="acres")

    soil_type = Column(String(100))

    main_crops = Column(Text)

    irrigation_type = Column(String(100))

    latitude = Column(Float, nullable=True)

    longitude = Column(Float, nullable=True)

    owner = relationship("User", back_populates="farms")

    land_photos = relationship(
        "LandPhoto",
        back_populates="farm",
        cascade="all, delete-orphan"
    )


# =====================================
# 3. LAND PHOTO VERIFICATION TABLE
# =====================================

class LandPhoto(Base):

    __tablename__ = "land_photos"

    id = Column(Integer, primary_key=True, index=True)

    farm_id = Column(Integer, ForeignKey("farms.id"), nullable=False)

    file_path = Column(String(500), nullable=False)

    verification_status = Column(
        String(30),
        default="pending"
    )

    admin_remarks = Column(Text, nullable=True)

    uploaded_at = Column(DateTime, default=datetime.utcnow)

    reviewed_at = Column(DateTime, nullable=True)

    farm = relationship("Farm", back_populates="land_photos")


# =====================================
# 4. AGRICULTURAL REQUEST TABLE
# =====================================

class AgriculturalRequest(Base):

    __tablename__ = "agricultural_requests"

    id = Column(Integer, primary_key=True, index=True)

    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)

    question = Column(Text, nullable=False)

    language = Column(String(30))

    request_type = Column(String(100))

    ai_response = Column(Text)

    model_used = Column(String(100))

    status = Column(String(30), default="submitted")

    created_at = Column(DateTime, default=datetime.utcnow)

    farmer = relationship("User", back_populates="requests")
