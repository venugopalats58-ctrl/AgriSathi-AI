
import requests
import streamlit as st

from api_client import API_BASE_URL


def show_soil_health_advisory(token, farmer):

    st.title("🌱 Soil Health Advisory")

    st.write(
        "Get AI-powered guidance about soil quality, "
        "soil nutrients and soil improvement."
    )

    st.divider()

    default_location = (
        farmer.get("village")
        or farmer.get("district")
        or "Karnataka"
    )

    with st.form("soil_health_form"):

        crop = st.text_input(
            "Main Crop",
            placeholder="Example: Tomato"
        )

        soil_type = st.selectbox(
            "Soil Type",
            [
                "Red Soil",
                "Black Soil",
                "Clay Soil",
                "Sandy Soil",
                "Loamy Soil",
                "Alluvial Soil",
                "Other / Unknown"
            ]
        )

        location = st.text_input(
            "Farm Location",
            value=default_location
        )

        land_area = st.text_input(
            "Land Area",
            placeholder="Example: 1 acre"
        )

        soil_ph = st.text_input(
            "Soil pH (if known)",
            value="Unknown"
        )

        symptoms = st.text_area(
            "Describe Soil or Crop Problems",
            placeholder="Example: Plants are growing slowly and lower leaves are turning yellow."
        )

        language = st.selectbox(
            "Select Language",
            ["Kannada", "English", "Telugu", "Tamil", "Hindi"]
        )

        submitted = st.form_submit_button(
            "Get Soil Advisory",
            use_container_width=True
        )

    if submitted:

        if not crop.strip() or not land_area.strip():
            st.warning("Please enter crop name and land area.")
            return

        payload = {
            "crop": crop.strip(),
            "soil_type": soil_type,
            "location": location.strip() or "Karnataka",
            "land_area": land_area.strip(),
            "symptoms": symptoms.strip(),
            "soil_ph": soil_ph.strip() or "Unknown",
            "language": language
        }

        headers = {
            "Authorization": f"Bearer {token}"
        }

        try:

            with st.spinner("Analyzing soil information..."):

                response = requests.post(
                    f"{API_BASE_URL}/farmer/soil-advisory/ask",
                    json=payload,
                    headers=headers,
                    timeout=120
                )

                response.raise_for_status()

                result = response.json()

            st.session_state.soil_health_result = result

        except requests.exceptions.HTTPError as error:

            st.error(
                f"Request failed: HTTP {error.response.status_code}"
            )
            st.code(error.response.text)

        except requests.exceptions.RequestException as error:

            st.error("Cannot connect to backend.")
            st.code(str(error))

    result = st.session_state.get("soil_health_result")

    if result:

        st.divider()
        st.subheader("🌾 Soil Health Advisory Result")

        st.write(result.get("answer", "No advisory received."))

        st.caption(f"Crop: {result.get('crop', 'Not available')}")
        st.caption(f"Soil Type: {result.get('soil_type', 'Not available')}")
        st.caption(f"AI Model: {result.get('model_used', 'Not available')}")

        st.info(
            "For accurate fertilizer recommendations, get your soil "
            "tested at an authorized soil testing laboratory."
        )
