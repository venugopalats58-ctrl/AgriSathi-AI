
from fastapi import APIRouter, Depends, HTTPException, Query

from backend.authentication.dependencies import get_current_farmer
from backend.agriculture.market_prices.market_service import (
    get_market_prices
)

router = APIRouter(
    prefix="/farmer/market-prices",
    tags=["Market Price Advisor"]
)


@router.get("/")
def fetch_market_prices(
    commodity: str = Query(..., min_length=2),
    state: str = Query(..., min_length=2),
    district: str = Query(..., min_length=2),
    current_farmer=Depends(get_current_farmer)
):
    """
    Get farmer-friendly market price comparison from AGMARKNET.
    """

    try:
        result = get_market_prices(
            commodity=commodity,
            state=state,
            district=district
        )

        return {
            "success": True,
            "farmer_id": current_farmer.id,
            "market_data": result
        }

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except RuntimeError as error:
        raise HTTPException(
            status_code=502,
            detail=str(error)
        )
