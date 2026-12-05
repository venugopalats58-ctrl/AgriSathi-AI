
from pathlib import Path
from uuid import uuid4

from fastapi import (
    APIRouter,
    Depends,
    File,
    Form,
    HTTPException,
    UploadFile
)
from sqlalchemy.orm import Session

from backend.database.db import get_db
from backend.database.models import Farm, LandPhoto
from backend.authentication.dependencies import get_current_farmer


router = APIRouter(
    prefix="/verification",
    tags=["Land Verification"]
)

# Project root/uploads/farms
UPLOAD_DIR = Path(__file__).resolve().parents[2] / "uploads" / "farms"

MAX_FILE_SIZE = 5 * 1024 * 1024
MAX_FILES = 5
MAX_LAND_AREA = 100000

ALLOWED_TYPES = {
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".png": "image/png",
    ".webp": "image/webp"
}

ALLOWED_LAND_UNITS = {
    "acres",
    "hectares",
    "cents"
}


def validate_image(filename: str, content_type: str, content: bytes):

    extension = Path(filename).suffix.lower()

    if extension not in ALLOWED_TYPES:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported image format: {extension}"
        )

    if content_type != ALLOWED_TYPES[extension]:
        raise HTTPException(
            status_code=400,
            detail="File extension and content type do not match."
        )

    if extension in [".jpg", ".jpeg"]:
        valid = content.startswith(b"\xff\xd8\xff")

    elif extension == ".png":
        valid = content.startswith(b"\x89PNG\r\n\x1a\n")

    else:
        valid = (
            len(content) >= 12
            and content[:4] == b"RIFF"
            and content[8:12] == b"WEBP"
        )

    if not valid:
        raise HTTPException(
            status_code=400,
            detail="The uploaded file is not a valid image."
        )

    return extension


@router.post("/land-photos/{farmer_id}", status_code=201)
async def upload_land_photos(
    farmer_id: int,

    farm_name: str = Form(...),
    land_area: float = Form(...),
    land_unit: str = Form("acres"),
    soil_type: str = Form("Unknown"),
    main_crops: str = Form(""),
    irrigation_type: str = Form("Unknown"),

    files: list[UploadFile] = File(...),

    current_farmer=Depends(get_current_farmer),
    db: Session = Depends(get_db)
):

    # =====================================
    # 1. AUTHENTICATION AND OWNERSHIP CHECK
    # =====================================

    if farmer_id != current_farmer.id:
        raise HTTPException(
            status_code=403,
            detail="You are not allowed to upload photos for another farmer."
        )

    # =====================================
    # 2. VALIDATE FARM DETAILS
    # =====================================

    if land_area <= 0 or land_area > MAX_LAND_AREA:
        raise HTTPException(
            status_code=400,
            detail="Land area must be greater than zero and within the allowed limit."
        )

    if not farm_name.strip():
        raise HTTPException(
            status_code=400,
            detail="Farm name is required."
        )

    if len(farm_name.strip()) > 100:
        raise HTTPException(
            status_code=400,
            detail="Farm name cannot exceed 100 characters."
        )

    land_unit = land_unit.strip().lower()

    if land_unit not in ALLOWED_LAND_UNITS:
        raise HTTPException(
            status_code=400,
            detail="Invalid land unit. Use acres, hectares, or cents."
        )

    if len(files) < 1 or len(files) > MAX_FILES:
        raise HTTPException(
            status_code=400,
            detail=f"Upload between 1 and {MAX_FILES} images."
        )

    # =====================================
    # 3. VALIDATE ALL IMAGES
    # =====================================

    validated_files = []

    for file in files:

        content = await file.read(MAX_FILE_SIZE + 1)

        if not content:
            raise HTTPException(
                status_code=400,
                detail=f"{file.filename} is empty."
            )

        if len(content) > MAX_FILE_SIZE:
            raise HTTPException(
                status_code=400,
                detail=f"{file.filename} exceeds the 5 MB limit."
            )

        extension = validate_image(
            file.filename or "",
            file.content_type or "",
            content
        )

        validated_files.append((content, extension))

    # =====================================
    # 4. CREATE FARM AND SAVE PHOTOS
    # =====================================

    farm = Farm(
        user_id=current_farmer.id,
        farm_name=farm_name.strip(),
        land_area=land_area,
        land_unit=land_unit,
        soil_type=soil_type.strip(),
        main_crops=main_crops.strip(),
        irrigation_type=irrigation_type.strip()
    )

    saved_paths = []

    try:

        db.add(farm)
        db.flush()

        UPLOAD_DIR.mkdir(
            parents=True,
            exist_ok=True
        )

        photo_records = []

        for content, extension in validated_files:

            filename = f"{uuid4().hex}{extension}"

            file_path = UPLOAD_DIR / filename

            file_path.write_bytes(content)

            saved_paths.append(file_path)

            photo_records.append(
                LandPhoto(
                    farm_id=farm.id,
                    file_path=str(
                        file_path.relative_to(UPLOAD_DIR.parents[1])
                    ),
                    verification_status="pending"
                )
            )

        db.add_all(photo_records)

        db.commit()

        db.refresh(farm)

    except Exception:
        db.rollback()

        for path in saved_paths:
            if path.exists():
                path.unlink()

        raise HTTPException(
            status_code=500,
            detail="Could not save farm photographs."
        )

    # =====================================
    # 5. RESPONSE
    # =====================================

    return {
        "message": "Farm details and photographs uploaded successfully.",
        "farmer_id": current_farmer.id,
        "farm_id": farm.id,
        "farm_name": farm.farm_name,
        "uploaded_photos": len(photo_records),
        "verification_status": "pending"
    }
