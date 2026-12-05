
import requests
import streamlit as st

from api_client import API_BASE_URL


def show_government_schemes(token, farmer):

    st.title("🏛️ Government Schemes Advisor")
    st.write(
        "Find agricultural government schemes and subsidies "
        "that may be relevant to your farm."
    )

    st.divider()

    district_default = farmer.get("district") or ""
    state_default = farmer.get("state") or "Karnataka"

    with st.form("government_schemes_form"):

        state = st.text_input(
            "State",
            value=state_default
        )

        district = st.text_input(
            "District",
            value=district_default
        )

        crop = st.text_input(
            "Main Crop",
            placeholder="Example: Tomato"
        )

        land_area = st.text_input(
            "Land Area",
            placeholder="Example: 2 acres"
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

        farmer_question = st.text_area(
            "What do you want to know?",
            placeholder=(
                "Example: What government schemes and "
                "subsidies are available for tomato farmers?"
            )
        )

        submitted = st.form_submit_button(
            "Find Government Schemes",
            use_container_width=True
        )

    if submitted:

        if not state.strip() or not crop.strip() or not farmer_question.strip():
            st.warning(
                "Please enter State, Main Crop and your question."
            )
            return

        payload = {
            "state": state.strip(),
            "district": district.strip() or "Not provided",
            "crop": crop.strip(),
            "land_area": land_area.strip() or "Not provided",
            "farmer_question": farmer_question.strip(),
            "language": language
        }

        headers = {
            "Authorization": f"Bearer {token}"
        }

        try:
            with st.spinner("Checking government scheme information..."):

                response = requests.post(
                    f"{API_BASE_URL}/farmer/schemes/advisory",
                    json=payload,
                    headers=headers,
                    timeout=120
                )

                response.raise_for_status()
                result = response.json()

            st.session_state.government_schemes_result = result

        except requests.exceptions.HTTPError as error:
            st.error(
                f"Request failed: HTTP {error.response.status_code}"
            )
            st.code(error.response.text)

        except requests.exceptions.RequestException as error:
            st.error("Could not connect to the backend.")
            st.code(str(error))

    result = st.session_state.get(
        "government_schemes_result"
    )

    if result:

        st.divider()
        st.subheader("📋 Government Schemes Advisory")

        st.write(result.get("answer", "No advisory was returned."))

        sources = result.get("official_sources", [])

        if sources:
            st.divider()
            st.subheader("🔗 Official Government Websites")

            for source in sources:

                name = source.get("name", "Government Scheme")
                website = source.get("official_website")

                st.markdown(f"**{name}**")

                if website:
                    st.markdown(f"[Visit Official Website]({website})")

                if source.get("verification_required"):
                    st.caption(
                        "Please verify current eligibility and benefits "
                        "on the official website."
                    )

        st.caption(
            f"AI Model: {result.get('model_used', 'Not available')}"
        )

        st.info(
            "Scheme eligibility, benefits and application status "
            "must be confirmed through the official government "
            "department or local agriculture office."
        )
