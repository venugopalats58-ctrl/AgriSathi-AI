
import streamlit as st
import pandas as pd
import requests

from api_client import get_market_prices


def show_market_price_advisor(token):

    st.title("📊 Market Price Advisor")
    st.write(
        "Check actual agricultural market prices "
        "reported by AGMARKNET."
    )

    st.divider()

    st.subheader("🔎 Search Market Prices")

    with st.form("market_price_form"):

        col1, col2, col3 = st.columns(3)

        with col1:
            commodity = st.text_input(
                "Crop / Commodity",
                value="Tomato"
            )

        with col2:
            state = st.text_input(
                "State",
                value="Karnataka"
            )

        with col3:
            district = st.text_input(
                "District",
                value="Chikkaballapur"
            )

        submitted = st.form_submit_button(
            "Get Market Prices",
            use_container_width=True
        )

    if submitted:

        if not commodity.strip() or not state.strip() or not district.strip():
            st.warning("Please enter all three fields.")
            return

        try:
            with st.spinner("Fetching actual market prices..."):

                response = get_market_prices(
                    token=token,
                    commodity=commodity.strip(),
                    state=state.strip(),
                    district=district.strip()
                )

            market_data = response["market_data"]

            st.session_state.market_price_result = market_data

        except requests.exceptions.HTTPError as error:

            status_code = error.response.status_code

            if status_code == 401:
                st.error("Your login session has expired. Please log in again.")
            else:
                st.error(f"Market price request failed: HTTP {status_code}")
                st.code(error.response.text)

            return

        except requests.exceptions.RequestException as error:
            st.error("Unable to connect to the backend.")
            st.code(str(error))
            return

        except Exception as error:
            st.error("Unable to retrieve market prices.")
            st.code(str(error))
            return

    if "market_price_result" not in st.session_state:
        st.info("Enter crop details and click Get Market Prices.")
        return

    market_data = st.session_state.market_price_result

    st.divider()

    st.subheader("📈 Market Price Summary")

    summary = market_data["summary"]

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Markets Searched",
        summary["markets_searched"]
    )

    col2.metric(
        "Markets With Data",
        summary["markets_with_data"]
    )

    col3.metric(
        "Total Records",
        summary["total_records"]
    )

    st.divider()

    st.subheader("🏆 Highest Reported Price")

    highest = summary["highest_reported_price"]

    st.success(
        f"{highest['market']} — "
        f"₹{highest['reported_price']:,.2f} "
        f"{highest['unit']}"
    )

    st.caption(f"Reported date: {highest['date']}")

    st.subheader("📉 Lowest Reported Price")

    lowest = summary["lowest_reported_price"]

    st.info(
        f"{lowest['market']} — "
        f"₹{lowest['reported_price']:,.2f} "
        f"{lowest['unit']}"
    )

    st.caption(f"Reported date: {lowest['date']}")

    st.divider()

    st.subheader("🏪 Latest Prices by Market")

    latest_prices = market_data["latest_market_prices"]

    if latest_prices:

        latest_df = pd.DataFrame(latest_prices)

        st.table(latest_df)

    else:
        st.warning("No latest market prices available.")
    
    # Market Price Comparison Chart
    if latest_prices:

        st.divider()
        st.subheader("📊 Market Price Comparison")

        chart_df = pd.DataFrame(latest_prices)

        chart_df = chart_df[
            ["market", "reported_price"]
        ].copy()

        chart_df = chart_df.set_index("market")

        st.bar_chart(
            chart_df,
            horizontal=True,
            x_label="Price (Rs./Quintal)",
            y_label="Market"
        )
 

    st.divider()

    st.subheader("📅 Historical Market Prices")

    historical = market_data["historical_records"]

    if historical:

        history_df = pd.DataFrame(historical)

        st.table(history_df)

    else:
        st.info("No historical records available.")

    if market_data.get("warnings"):

        st.subheader("⚠️ Data Warnings")

        for warning in market_data["warnings"]:
            st.warning(warning)

    st.caption(market_data.get("note", ""))
    st.caption("Source: AGMARKNET")
