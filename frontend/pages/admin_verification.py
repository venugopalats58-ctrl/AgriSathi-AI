
import requests
import streamlit as st

from api_client import API_BASE_URL


def show_verification_page():

    st.title("Admin - Land Verification")
    st.write("Review and verify farmer land photographs.")
    st.divider()

    admin_key = st.text_input(
        "Admin Key",
        type="password",
        key="verification_admin_key"
    )

    if not admin_key:
        st.info("Enter your admin key to continue.")
        return

    headers = {"x-admin-key": admin_key}

    if st.button("Load Pending Verifications", use_container_width=True):

        try:
            response = requests.get(
                f"{API_BASE_URL}/admin/pending-verifications",
                headers=headers,
                timeout=60
            )
            response.raise_for_status()

            st.session_state.pending_verifications = response.json()
            st.session_state.verification_loaded = True

        except requests.exceptions.RequestException as error:
            st.error(f"Could not load requests: {error}")
            return

    if not st.session_state.get("verification_loaded", False):
        return

    data = st.session_state.get("pending_verifications", {})
    verifications = data.get("verifications", [])

    st.metric("Pending Land Photos", data.get("total_pending_photos", 0))

    if not verifications:
        st.success("No pending land photographs.")
        return

    for item in verifications:

        photo_id = item["photo_id"]

        with st.container(border=True):

            st.subheader(item["farm_name"])

            col1, col2 = st.columns(2)

            with col1:
                st.write("**Farmer:**", item["farmer_name"])
                st.write("**Email:**", item["farmer_email"])
                st.write("**Phone:**", item["farmer_phone"])

            with col2:
                st.write("**Farm ID:**", item["farm_id"])
                st.write(
                    "**Land Area:**",
                    f'{item["land_area"]} {item["land_unit"]}'
                )
                st.write("**Soil:**", item["soil_type"])
                st.write("**Crops:**", item["main_crops"])
                st.write("**Irrigation:**", item["irrigation_type"])

            st.caption(f"Photo ID: {photo_id}")
            st.caption(f'Uploaded: {item["uploaded_at"]}')

            try:
                image_response = requests.get(
                    f"{API_BASE_URL}/admin/land-photos/{photo_id}/image",
                    headers=headers,
                    timeout=60
                )
                image_response.raise_for_status()

                st.image(
                    image_response.content,
                    caption=f"Land Photo {photo_id}",
                    use_container_width=True
                )

            except requests.exceptions.RequestException as error:
                st.error(f"Could not load photograph: {error}")

            remarks = st.text_area(
                "Admin Remarks",
                key=f"remarks_{photo_id}",
                placeholder="Required when rejecting."
            )

            approve_col, reject_col = st.columns(2)

            with approve_col:
                approve = st.button(
                    "Approve",
                    key=f"approve_{photo_id}",
                    use_container_width=True
                )

            with reject_col:
                reject = st.button(
                    "Reject",
                    key=f"reject_{photo_id}",
                    use_container_width=True
                )

            if approve or reject:

                status = "approved" if approve else "rejected"

                if status == "rejected" and not remarks.strip():
                    st.warning("Enter remarks before rejecting.")
                    continue

                try:
                    result = requests.put(
                        f"{API_BASE_URL}/admin/verify/{photo_id}",
                        headers=headers,
                        params={
                            "status": status,
                            "remarks": remarks.strip()
                        },
                        timeout=60
                    )
                    result.raise_for_status()

                    st.success(f"Photo {photo_id} {status} successfully!")

                    st.session_state.verification_loaded = False
                    st.session_state.pending_verifications = {}

                    st.rerun()

                except requests.exceptions.RequestException as error:
                    st.error(f"Verification failed: {error}")


# Compatibility with the function imported by app.py
def show_admin_verification():
    show_verification_page()
