
import requests
from datetime import datetime

BASE_URL = "https://api.agmarknet.gov.in/v1"

FILTERS_URL = f"{BASE_URL}/daily-price-arrival/filters"
PRICE_URL = f"{BASE_URL}/prices-and-arrivals/market-price/lastweek"

HEADERS = {
    "Accept": "application/json, text/plain, */*",
    "Origin": "https://agmarknet.gov.in",
    "Referer": "https://agmarknet.gov.in/",
    "User-Agent": "Mozilla/5.0"
}

def get_market_prices(commodity: str, state: str, district: str):

    commodity = commodity.strip()
    state = state.strip()
    district = district.strip()

    if not commodity or not state or not district:
        raise ValueError("Commodity, state and district are required.")

    session = requests.Session()
    session.headers.update(HEADERS)

    try:
        print("Connecting to AGMARKNET...")

        # 1. Fetch filters
        response = session.get(FILTERS_URL, timeout=30)
        response.raise_for_status()

        filter_result = response.json()

        if not filter_result.get("status"):
            raise RuntimeError("Unable to retrieve AGMARKNET filters.")

        filters = filter_result["data"]

        # 2. Find commodity
        commodity_item = next(
            (item for item in filters["cmdt_data"]
             if item["cmdt_name"].lower() == commodity.lower()),
            None
        )

        if not commodity_item:
            raise ValueError(f"Commodity not found: {commodity}")

        # 3. Find state
        state_item = next(
            (item for item in filters["state_data"]
             if item["state_name"].lower() == state.lower()),
            None
        )

        if not state_item:
            raise ValueError(f"State not found: {state}")

        # 4. Find district
        district_item = next(
            (item for item in filters["district_data"]
             if item["district_name"].lower() == district.lower()
             and item["state_id"] == state_item["state_id"]),
            None
        )

        if not district_item:
            raise ValueError(f"District not found: {district}")

        # 5. Find markets
        markets = [
            market for market in filters["market_data"]
            if market["district_id"] == district_item["id"]
        ]

        if not markets:
            raise ValueError(f"No markets found in {district}.")

        records = []
        warnings = []
        markets_with_data = set()

        # 6. Fetch market prices
        for market in markets:

            params = {
                "marketId": market["id"],
                "stateId": state_item["state_id"],
                "commodityId": commodity_item["cmdt_id"],
                "includeExcel": "false"
            }

            try:
                price_response = session.get(
                    PRICE_URL,
                    params=params,
                    timeout=30
                )

                price_response.raise_for_status()
                result = price_response.json()

                if not result.get("success"):
                    warnings.append(
                        f"No data returned for {market['mkt_name']}"
                    )
                    continue

                date_columns = [
                    column["key"]
                    for column in result.get("columns", [])
                    if column["key"] not in ("variety", "unitOfPrice")
                ]

                for row in result.get("data", []):

                    for date in date_columns:
                        value = row.get(date)

                        if value is None:
                            continue

                        try:
                            price = float(value)
                        except (ValueError, TypeError):
                            continue

                        if price <= 0:
                            continue

                        records.append({
                            "market": market["mkt_name"],
                            "variety": row.get("variety"),
                            "date": date,
                            "reported_price": price,
                            "unit": row.get("unitOfPrice", "Rs./Quintal")
                        })

                        markets_with_data.add(market["mkt_name"])

            except requests.RequestException as error:
                warnings.append(
                    f"{market['mkt_name']}: {str(error)}"
                )

        if not records:
            raise RuntimeError(
                "No reported market prices were returned. "
                + "; ".join(warnings)
            )

        # 7. Find latest reported price for each market
        latest_by_market = {}

        for record in records:
            market_name = record["market"]

            if (
                market_name not in latest_by_market
                or record["date"] > latest_by_market[market_name]["date"]
            ):
                latest_by_market[market_name] = record

        latest_prices = list(latest_by_market.values())

        # 8. Compare latest reported market prices
        highest_price = max(
            latest_prices,
            key=lambda item: item["reported_price"]
        )

        lowest_price = min(
            latest_prices,
            key=lambda item: item["reported_price"]
        )

        # 9. Sort latest prices by date and market
        latest_prices.sort(
            key=lambda item: (item["date"], item["market"]),
            reverse=True
        )

        # 10. Prepare farmer-friendly response
        return {
            "success": True,
            "source": "AGMARKNET",
            "commodity": commodity,
            "state": state,
            "district": district,

            "summary": {
                "markets_searched": len(markets),
                "markets_with_data": len(markets_with_data),
                "total_records": len(records),
                "highest_reported_price": highest_price,
                "lowest_reported_price": lowest_price
            },

            "latest_market_prices": latest_prices,

            "historical_records": records,

            "warnings": warnings,

            "note": (
                "Prices are actual reported market data from AGMARKNET. "
                "Dates may differ between markets. "
                "These prices are not guaranteed selling prices."
            )
        }

    except requests.RequestException as error:
        raise RuntimeError(
            f"AGMARKNET connection failed: {error}"
        )

    finally:
        session.close()