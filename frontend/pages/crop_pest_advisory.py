
import requests
import streamlit as st

from api_client import API_BASE_URL


def show_crop_pest_advisory(token, farmer):

    st.title("🌿 Crop & Pest Advisory")

    st.write(
        "Get AI-powered guidance about crop diseases, "
        "pests, symptoms and safe prevention methods."
    )

    st.divider()

    default_location = (
        farmer.get("village")
        or farmer.get("district")
        or "Karnataka"
    )

    with st.form("crop_pest_advisory_form"):

        crop = st.text_input(
            "Crop Name",
            placeholder="Example: Tomato"
        )

        symptoms = st.text_area(
            "Describe Crop Symptoms",
            placeholder=(
                "Example: Tomato leaves are turning yellow, "
                "leaves have small spots and plants are drying."
            ),
            height=130
        )

        location = st.text_input(
            "Farm Location",
            value=default_location
        )

        language = st.selectbox(
            "Select Language",
            [
                "Kannada",
                "English",
                "Telugu",
                "Tamil",
                "Hindi"
            ]
        )

        submitted = st.form_submit_button(
            "Get Crop Advisory",
            use_container_width=True
        )

    if submitted:

        if not crop.strip() or not symptoms.strip():
            st.warning("Please enter crop name and symptoms.")
            return

        if len(crop.strip()) < 2:
            st.warning("Crop name must contain at least 2 characters.")
            return

        if len(symptoms.strip()) < 5:
            st.warning("Please describe the symptoms in more detail.")
            return

        payload = {
            "crop": crop.strip(),
            "symptoms": symptoms.strip(),
            "location": location.strip() or "India",
            "language": language
        }

        headers = {
            "Authorization": f"Bearer {token}"
        }

        try:

            with st.spinner("Analyzing crop symptoms..."):

                response = requests.post(
                    f"{API_BASE_URL}/farmer/crop-advisory/ask",
                    json=payload,
                    headers=headers,
                    timeout=120
                )

                response.raise_for_status()

                result = response.json()

            st.session_state.crop_pest_result = result

        except requests.exceptions.HTTPError as error:

            st.error(
                f"Request failed: HTTP {error.response.status_code}"
            )

            st.code(error.response.text)

        except requests.exceptions.RequestException as error:

            st.error("Cannot connect to AgriSathi AI backend.")
            st.code(str(error))

    result = st.session_state.get("crop_pest_result")

    if result:

        st.divider()

        st.subheader("🌱 Crop Advisory Result")

        st.write(result.get("answer", "No advisory received."))

        st.caption(
            f"Crop: {result.get('crop', 'Not available')}"
        )

        st.caption(
            f"AI Model: {result.get('model_used', 'Not available')}"
        )

        st.info(
            "AI suggestions are preliminary. Confirm the pest or "
            "disease before applying pesticides. Follow product labels "
            "and consult a local agriculture officer for treatment."
        )
