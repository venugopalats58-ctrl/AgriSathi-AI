
import requests
import streamlit as st

from frontend.api_client import API_BASE_URL
from api_client import login_farmer, get_dashboard



def show_farm_profile(token, farmer=None):

    st.title("🌾 Farm Profile")
    st.write("View your farmer details and manage your registered farms.")

    headers = {
        "Authorization": f"Bearer {token}"
    }

    # --------------------------------
    # 1. FETCH FARMER DASHBOARD DATA
    # --------------------------------

    try:
        response = requests.get(
            f"{API_BASE_URL}/farmer/dashboard",
            headers=headers,
            timeout=30
        )
        response.raise_for_status()
        dashboard = response.json()

    except requests.exceptions.HTTPError as error:
        if error.response is not None and error.response.status_code == 401:
            st.error("Your session has expired. Please log in again.")
        else:
            st.error("Could not load your farm profile.")
            st.code(str(error))
        return

    except requests.exceptions.RequestException as error:
        st.error("Cannot connect to the AgriSathi AI backend.")
        st.code(str(error))
        return

    farmer_details = dashboard.get("farmer", {})
    farms = dashboard.get("farms", [])

    farmer_id = farmer_details.get("id")

    # --------------------------------
    # 2. FARMER INFORMATION
    # --------------------------------

    st.subheader("👨‍🌾 Farmer Information")

    col1, col2 = st.columns(2)

    with col1:
        st.write("**Full Name**")
        st.write(farmer_details.get("full_name") or "Not provided")

        st.write("**Email**")
        st.write(farmer_details.get("email") or "Not provided")

        st.write("**Phone**")
        st.write(farmer_details.get("phone") or "Not provided")

    with col2:
        st.write("**District**")
        st.write(farmer_details.get("district") or "Not provided")

        st.write("**Village**")
        st.write(farmer_details.get("village") or "Not provided")

        st.write("**Preferred Language**")
        st.write(
            farmer_details.get("preferred_language") or "Kannada"
        )

    verification_status = farmer_details.get("is_verified", False)

    if verification_status:
        st.success("Farmer verification: Verified")
    else:
        st.warning("Farmer verification: Not yet verified")

    st.divider()

    # --------------------------------
    # 3. FARM SUMMARY
    # --------------------------------

    st.subheader("🚜 Your Registered Farms")

    total_farms = len(farms)

    col1, col2 = st.columns(2)

    with col1:
        st.metric("Total Registered Farms", total_farms)

    with col2:
        st.metric(
            "Farmer Verification",
            "Verified" if verification_status else "Pending"
        )

    if not farms:
        st.info(
            "You have not registered any farms yet. "
            "Use the form below to register your first farm."
        )

    # --------------------------------
    # 4. DISPLAY EXISTING FARMS
    # --------------------------------

    for index, farm in enumerate(farms, start=1):

        with st.expander(
            f"🌱 Farm {index}: {farm.get('farm_name') or 'Unnamed Farm'}",
            expanded=True
        ):

            col1, col2 = st.columns(2)

            with col1:
                st.write("**Farm Name**")
                st.write(farm.get("farm_name") or "Not provided")

                st.write("**Land Area**")
                area = farm.get("land_area")
                unit = farm.get("land_unit") or "acres"

                if area is not None:
                    st.write(f"{area} {unit}")
                else:
                    st.write("Not provided")

                st.write("**Soil Type**")
                st.write(farm.get("soil_type") or "Not provided")

            with col2:
                st.write("**Main Crops**")
                st.write(farm.get("main_crops") or "Not provided")

                st.write("**Irrigation Type**")
                st.write(
                    farm.get("irrigation_type") or "Not provided"
                )

                st.write("**Farm ID**")
                st.write(farm.get("farm_id", "N/A"))

            # Land photo verification details
            st.write("**Land Photo Verification**")

            photos = farm.get("photos", [])

            if photos:
                for photo in photos:
                    status = photo.get("status", "pending")
                    photo_id = photo.get("photo_id", "N/A")

                    st.write(f"Photo ID: {photo_id}")

                    if status == "approved":
                        st.success("Status: Approved")
                    elif status == "rejected":
                        st.error("Status: Rejected")
                    else:
                        st.warning(f"Status: {status.title()}")

                    if photo.get("remarks"):
                        st.caption(
                            f"Admin remarks: {photo['remarks']}"
                        )
            else:
                st.info("No land photos found for this farm.")

    st.divider()

    # --------------------------------
    # 5. REGISTER A NEW FARM
    # --------------------------------

    st.subheader("➕ Register a New Farm")

    st.write(
        "Enter your farm details and upload 1–5 clear land photographs."
    )

    with st.form("register_farm_form", clear_on_submit=True):

        farm_name = st.text_input(
            "Farm Name",
            placeholder="Example: My Tomato Farm"
        )

        col1, col2 = st.columns(2)

        with col1:
            land_area = st.number_input(
                "Land Area",
                min_value=0.0,
                value=1.0,
                step=0.5
            )

        with col2:
            land_unit = st.selectbox(
                "Land Unit",
                ["acres", "hectares", "guntas"]
            )

        soil_type = st.selectbox(
            "Soil Type",
            [
                "Red Soil",
                "Black Soil",
                "Alluvial Soil",
                "Sandy Soil",
                "Clay Soil",
                "Laterite Soil",
                "Other",
                "Unknown"
            ]
        )

        main_crops = st.text_input(
            "Main Crops",
            placeholder="Example: Tomato, Ragi, Groundnut"
        )

        irrigation_type = st.selectbox(
            "Irrigation Type",
            [
                "Drip Irrigation",
                "Sprinkler Irrigation",
                "Canal Irrigation",
                "Borewell",
                "Rainfed",
                "Other",
                "Unknown"
            ]
        )

        uploaded_photos = st.file_uploader(
            "Upload Land Photographs",
            type=["jpg", "jpeg", "png", "webp"],
            accept_multiple_files=True,
            help="Upload between 1 and 5 images. Maximum 5 MB per image."
        )

        submitted = st.form_submit_button(
            "Register Farm",
            type="primary",
            use_container_width=True
        )

    if submitted:

        if not farmer_id:
            st.error("Farmer ID is missing. Please log in again.")
            return

        if not farm_name.strip():
            st.warning("Please enter your farm name.")

        elif land_area <= 0:
            st.warning("Land area must be greater than zero.")

        elif not uploaded_photos:
            st.warning("Please upload at least one land photograph.")

        elif len(uploaded_photos) > 5:
            st.warning("You can upload a maximum of 5 photographs.")
            
        elif any(photo.size > 5 * 1024 * 1024 for photo in uploaded_photos):
            st.warning("Each photograph must be 5 MB or smaller.")

        else:

            files = [
                (
                    "files",
                    (
                        photo.name,
                        photo.getvalue(),
                        photo.type or "application/octet-stream"
                    )
                )
                for photo in uploaded_photos
            ]

            form_data = {
                "farm_name": farm_name.strip(),
                "land_area": str(land_area),
                "land_unit": land_unit,
                "soil_type": soil_type,
                "main_crops": main_crops.strip(),
                "irrigation_type": irrigation_type
            }

            try:
                with st.spinner("Registering your farm..."):

                    upload_response = requests.post(
                        f"{API_BASE_URL}/verification/land-photos/{farmer_id}",
                        headers=headers,
                        data=form_data,
                        files=files,
                        timeout=120
                    )

                    upload_response.raise_for_status()
                    result = upload_response.json()

                st.success(
                    result.get(
                        "message",
                        "Farm registered successfully!"
                    )
                )

                st.info(
                    f"Farm ID: {result.get('farm_id', 'N/A')} | "
                    f"Photos uploaded: {result.get('uploaded_photos', 0)} | "
                    f"Verification: {result.get('verification_status', 'pending')}"
                )

                st.rerun()

            except requests.exceptions.HTTPError as error:

                if error.response is not None:
                    try:
                        detail = error.response.json().get(
                            "detail",
                            error.response.text
                        )
                    except ValueError:
                        detail = error.response.text

                    st.error(f"Farm registration failed: {detail}")
                else:
                    st.error(f"Farm registration failed: {error}")

            except requests.exceptions.RequestException as error:
                st.error("Could not connect to the backend.")
                st.code(str(error))

    st.divider()

    st.caption(
        "AgriSathi AI — Your farm information is used to support "
        "agricultural advisory and land verification."
    )
