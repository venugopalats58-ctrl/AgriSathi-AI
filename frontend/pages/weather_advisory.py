
import requests
import streamlit as st

from api_client import API_BASE_URL


def show_weather_advisory(token, farmer):

    st.title("🌦️ Weather & Rainfall Advisory")

    st.write(
        "Get weather updates and farming recommendations "
        "based on your location and crop."
    )

    st.divider()

    # Default location from farmer profile
    default_location = (
        farmer.get("village")
        or farmer.get("district")
        or "Bagepalli, Karnataka"
    )

    with st.form("weather_advisory_form"):

        location = st.text_input(
            "Your Location",
            value=default_location
        )

        crop = st.text_input(
            "Crop Name",
            placeholder="Example: Tomato"
        )

        language = st.selectbox(
            "Select Response Language",
            [
                "Kannada",
                "English",
                "Telugu",
                "Tamil",
                "Hindi"
            ]
        )

        submitted = st.form_submit_button(
            "Get Weather Advisory",
            use_container_width=True
        )

    if submitted:

        if not location.strip() or not crop.strip():
            st.warning("Please enter both location and crop name.")

        else:

            payload = {
                "location": location.strip(),
                "crop": crop.strip(),
                "language": language
            }

            headers = {
                "Authorization": f"Bearer {token}"
            }

            try:

                with st.spinner(
                    "Getting weather information and generating advice..."
                ):

                    response = requests.post(
                        f"{API_BASE_URL}/farmer/weather/advisory",
                        json=payload,
                        headers=headers,
                        timeout=120
                    )

                if response.status_code == 200:

                    result = response.json()

                    st.session_state["weather_advisory_result"] = result

                    st.success("Weather advisory generated successfully!")

                else:

                    try:
                        error_message = response.json().get(
                            "detail",
                            response.text
                        )
                    except ValueError:
                        error_message = response.text

                    st.error(
                        f"API Error ({response.status_code}): "
                        f"{error_message}"
                    )

            except requests.exceptions.Timeout:

                st.error(
                    "The request timed out. Please try again."
                )

            except requests.exceptions.RequestException as error:

                st.error(f"Unable to connect to backend: {error}")

    # Display saved result
    result = st.session_state.get("weather_advisory_result")

    if result:

        st.divider()
        st.subheader("🌱 Weather-Based Farming Recommendations")

        st.write(f"**Location:** {result.get('location', 'N/A')}")
        st.write(f"**Crop:** {result.get('crop', 'N/A')}")

        st.markdown(result.get("answer", "No advisory available."))

        with st.expander("View Actual Weather Data"):
            st.json(result.get("weather_data", {}))

        st.caption(
            f"AI Model: {result.get('model_used', 'N/A')}"
        )

        st.info(
            "Weather forecasts can change. Check updated local "
            "weather information before making important farming decisions."
        )
