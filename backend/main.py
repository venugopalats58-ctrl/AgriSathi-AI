
from fastapi import FastAPI
from fastapi.openapi.utils import get_openapi

# Database
from backend.database.db import create_tables
from backend.database import models

# Authentication
from backend.authentication.register import router as register_router
from backend.authentication.login import router as login_router
from backend.authentication.dashboard import router as dashboard_router

# AI Assistant
from backend.ai_engine.routes import router as ai_router

# Agriculture services
from backend.agriculture.pest_advisor.routes import router as crop_advisory_router
from backend.agriculture.soil_advisor.routes import router as soil_advisory_router
from backend.agriculture.weather.routes import router as weather_router

from backend.agriculture.government_schemes.routes import (
    router as schemes_router
)

from backend.agriculture.market_prices.routes import (
    router as market_prices_router
)

# Land verification
from backend.verification.land_upload import router as land_upload_router
from backend.verification.admin import router as admin_router


# ==========================================
# FASTAPI APPLICATION
# ==========================================

app = FastAPI(
    title="AgriSathi AI",
    description="Multilingual AI Agricultural Assistant",
    version="1.0.0"
)


# ==========================================
# DATABASE INITIALIZATION
# ==========================================

@app.on_event("startup")
def startup():

    print("Initializing AgriSathi AI database...")

    create_tables()

    print("Database tables created successfully!")
    print("AgriSathi AI is ready!")


# ==========================================
# REGISTER API ROUTERS
# ==========================================

app.include_router(register_router)
app.include_router(login_router)
app.include_router(dashboard_router)

app.include_router(ai_router)

app.include_router(crop_advisory_router)
app.include_router(soil_advisory_router)
app.include_router(weather_router)

app.include_router(schemes_router)
app.include_router(market_prices_router)

app.include_router(land_upload_router)
app.include_router(admin_router)


# ==========================================
# HOME ENDPOINT
# ==========================================

@app.get("/")
def home():

    return {
        "message": "Welcome to AgriSathi AI",
        "status": "Running"
    }


# ==========================================
# CUSTOM SWAGGER OPENAPI
# ==========================================

def custom_openapi():

    if app.openapi_schema:
        return app.openapi_schema

    openapi_schema = get_openapi(
        title=app.title,
        version=app.version,
        description=app.description,
        routes=app.routes
    )

    upload_schema = openapi_schema.get(
        "components", {}
    ).get(
        "schemas", {}
    ).get(
        "Body_upload_land_photos_verification_land_photos__farmer_id__post"
    )

    if upload_schema:

        properties = upload_schema.get("properties", {})

        if "files" in properties:

            properties["files"]["items"] = {
                "type": "string",
                "format": "binary"
            }

    app.openapi_schema = openapi_schema

    return app.openapi_schema


app.openapi = custom_openapi
