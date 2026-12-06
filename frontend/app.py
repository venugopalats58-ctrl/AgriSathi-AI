
import streamlit as st
import requests
import html
import re

from api_client import login_farmer, register_farmer, get_dashboard
from pages.market_prices import show_market_price_advisor
from pages.ask_ai import show_ask_ai
from pages.farm_profile import show_farm_profile
from pages.admin_verification import show_admin_verification
from pages.government_schemes import show_government_schemes
from pages.crop_pest_advisory import show_crop_pest_advisory
from pages.soil_health_advisory import show_soil_health_advisory
from pages.weather_advisory import show_weather_advisory


# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="AgriSathi AI | Smart Farming",
    page_icon="🌱",
    layout="wide",
    initial_sidebar_state="collapsed"
)


# ==========================================
# SESSION STATE
# ==========================================

if "token" not in st.session_state:
    st.session_state.token = None

if "farmer" not in st.session_state:
    st.session_state.farmer = None


# ==========================================
# CUSTOM WEBSITE DESIGN
# ==========================================

st.markdown("""
<style>

/* Main background */
.stApp {
    background: #f7f8f1;
    color: #243b2b;
    font-family: 'Arial', sans-serif;
}

/* Hide Streamlit branding */
#MainMenu {
    visibility: hidden;
}

footer {
    visibility: hidden;
}

header[data-testid="stHeader"] {
    background: transparent;
}

/* Main content width */
.block-container {
    padding-top: 1.5rem;
    padding-bottom: 3rem;
    max-width: 1400px;
}

/* Top navigation */
div[role="radiogroup"] {
    gap: 8px;
    flex-wrap: wrap;
}

div[role="radiogroup"] label {
    background: white;
    border: 1px solid #e3e9df;
    border-radius: 22px;
    padding: 8px 15px;
    transition: 0.2s;
}

div[role="radiogroup"] label:hover {
    background: #e9f4e8;
    border-color: #4c8b50;
}

/* Buttons */
.stButton > button,
.stFormSubmitButton > button {
    background: #267344;
    color: white;
    border: none;
    border-radius: 12px;
    padding: 0.65rem 1.3rem;
    font-weight: 700;
    transition: 0.2s;
}

.stButton > button:hover,
.stFormSubmitButton > button:hover {
    background: #185b34;
    color: white;
    border: none;
}

/* Inputs */
.stTextInput input,
.stTextArea textarea,
.stSelectbox div[data-baseweb="select"] {
    border-radius: 10px;
}

/* Metrics */
div[data-testid="stMetric"] {
    background: white;
    padding: 20px;
    border-radius: 16px;
    border: 1px solid #e7ebdf;
    box-shadow: 0 3px 12px rgba(30, 70, 35, 0.05);
}

/* Expanders */
div[data-testid="stExpander"] {
    background: white;
    border: 1px solid #e5eadf;
    border-radius: 12px;
}

/* Hero section */
.agri-hero {
    background:
        linear-gradient(90deg,
        rgba(7, 42, 24, 0.92),
        rgba(18, 68, 36, 0.68),
        rgba(20, 50, 22, 0.12)),
        url("https://images.unsplash.com/photo-1500382017468-9049fed747ef?w=1800");
    background-size: cover;
    background-position: center;
    min-height: 390px;
    border-radius: 24px;
    padding: 65px 55px;
    color: white;
    display: flex;
    flex-direction: column;
    justify-content: center;
    box-shadow: 0 12px 30px rgba(20, 60, 30, 0.15);
}

.agri-hero h1 {
    color: white;
    font-size: 48px;
    line-height: 1.12;
    font-weight: 800;
    margin-bottom: 12px;
}

.agri-hero p {
    color: #f0f5e9;
    font-size: 18px;
    max-width: 550px;
    line-height: 1.6;
}

.hero-tag {
    color: #e5f4c7;
    font-weight: 700;
    letter-spacing: 2px;
    font-size: 13px;
    text-transform: uppercase;
    margin-bottom: 15px;
}

/* Feature cards */
.feature-card {
    background: white;
    padding: 25px 22px;
    border-radius: 18px;
    border: 1px solid #e8eddf;
    min-height: 165px;
    box-shadow: 0 4px 15px rgba(30, 70, 35, 0.05);
    transition: 0.2s;
}

.feature-card:hover {
    transform: translateY(-4px);
    box-shadow: 0 10px 24px rgba(30, 70, 35, 0.10);
}

.feature-icon {
    font-size: 32px;
    margin-bottom: 12px;
}

.feature-card h3 {
    color: #245b36;
    font-size: 19px;
    margin: 5px 0;
}

.feature-card p {
    color: #69776b;
    font-size: 14px;
    line-height: 1.5;
}

/* Section headings */
.section-heading {
    color: #244d31;
    font-size: 28px;
    font-weight: 800;
    margin-top: 30px;
    margin-bottom: 8px;
}

.section-description {
    color: #738071;
    font-size: 15px;
    margin-bottom: 22px;
}

/* Login card */
.login-card {
    background: white;
    padding: 25px;
    border: 1px solid #e6ebdf;
    border-radius: 18px;
    box-shadow: 0 6px 22px rgba(30, 70, 35, 0.06);
}

/* Dashboard welcome */
.dashboard-hero {
    background: linear-gradient(120deg, #164b2d, #39834b);
    padding: 30px;
    border-radius: 20px;
    color: white;
    margin-bottom: 24px;
}

.dashboard-hero h2 {
    color: white;
    font-size: 30px;
    margin-bottom: 8px;
}

.dashboard-hero p {
    color: #e1f1df;
    margin-bottom: 0;
}

/* Footer */
.agri-footer {
    text-align: center;
    padding: 30px 10px 10px;
    color: #7a887a;
    font-size: 13px;
}

@media (max-width: 768px) {
    .agri-hero {
        padding: 35px 24px;
        min-height: 320px;
    }

    .agri-hero h1 {
        font-size: 34px;
    }
}

</style>
""", unsafe_allow_html=True)


# ==========================================
# HEADER
# ==========================================

header_col1, header_col2 = st.columns([4, 1])

with header_col1:
    st.markdown("""
    <div style="display:flex;align-items:center;gap:10px;padding:8px 0 15px;">
        <span style="font-size:35px;">🌱</span>
        <div>
            <div style="font-size:25px;font-weight:800;color:#245b36;">
                AgriSathi AI
            </div>
            <div style="font-size:11px;color:#758374;letter-spacing:1px;">
                SMART FARMING • BETTER FUTURE
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

with header_col2:
    if st.session_state.token:
        if st.button("Logout", use_container_width=True):
            st.session_state.token = None
            st.session_state.farmer = None

            for key in [
                "market_price_result",
                "ask_ai_result",
                "government_schemes_result",
                "agrisathi_question_input"
            ]:
                st.session_state.pop(key, None)

            st.rerun()


st.divider()


# ==========================================
# NAVIGATION
# ==========================================

pages = [
    "Home",
    "Ask AgriSathi AI",
    "Crop & Pest",
    "Soil Health",
    "Weather",
    "Market Prices",
    "Government Schemes",
    "Farm Profile",
    "Admin"
]

selected_page = st.radio(
    "Navigation",
    pages,
    horizontal=True,
    label_visibility="collapsed",
    key="main_navigation"
)


# ==========================================
# LOGIN PAGE
# ==========================================

def show_login():

    st.markdown("""
    <div class="agri-hero">
        <div class="hero-tag">🌾 Your digital farming partner</div>
        <h1>Welcome to<br>AgriSathi AI</h1>
        <p>
            Smarter farming starts here. Get AI-powered crop guidance,
            weather updates, soil recommendations and market information
            in your own language.
        </p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown(
        '<div class="section-heading">Why Choose AgriSathi AI?</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="section-description">'
        'Everything farmers need, together in one place.'
        '</div>',
        unsafe_allow_html=True
    )

    feature_cols = st.columns(4)

    features = [
        ("🤖", "AI Farming Assistant",
         "Ask farming questions and get helpful AI guidance."),
        ("🌿", "Crop & Pest Advisory",
         "Understand crop problems and pest symptoms."),
        ("🌦️", "Weather Updates",
         "Get weather information for your farming location."),
        ("📈", "Market Prices",
         "Explore agricultural market price information.")
    ]

    for col, feature in zip(feature_cols, features):
        with col:
            st.markdown(f"""
            <div class="feature-card">
                <div class="feature-icon">{feature[0]}</div>
                <h3>{feature[1]}</h3>
                <p>{feature[2]}</p>
            </div>
            """, unsafe_allow_html=True)

    st.markdown(
        '<div class="section-heading">Farmer Account</div>',
        unsafe_allow_html=True
    )

    account_option = st.radio(
        "Choose an option",
        ["Farmer Login", "Create New Account"],
        horizontal=True,
        key="account_option"
    )

    # ==========================================
    # EXISTING FARMER LOGIN
    # ==========================================

    if account_option == "Farmer Login":

        st.write("Login to access your personal farming assistant.")

        with st.container(border=True):

            with st.form("login_form"):

                identifier = st.text_input(
                    "Email or Phone Number",
                    placeholder="Enter your email or phone number"
                )

                password = st.text_input(
                    "Password",
                    type="password",
                    placeholder="Enter your password"
                )

                submitted = st.form_submit_button(
                    "Login to AgriSathi AI",
                    use_container_width=True
                )

                if submitted:

                    if not identifier or not password:
                        st.warning("Please enter your login details.")

                    else:
                        try:
                            with st.spinner("Logging you in..."):
                                result = login_farmer(identifier, password)

                            st.session_state.token = result["access_token"]
                            st.session_state.farmer = result["farmer"]

                            st.success("Login successful!")
                            st.rerun()

                        except requests.exceptions.HTTPError as error:
                            try:
                                message = error.response.json().get(
                                    "detail", "Login failed."
                                )
                            except Exception:
                                message = "Login failed. Please check your details."

                            st.error(f"Login failed: {message}")

                        except requests.exceptions.RequestException:
                            st.error(
                                "Cannot connect to AgriSathi AI backend. "
                                "Please try again later."
                            )

    # ==========================================
    # NEW FARMER REGISTRATION
    # ==========================================

    else:

        st.write(
            "New to AgriSathi AI? Create your account to get started."
        )

        with st.container(border=True):

            st.subheader("👨‍🌾 Create Your Farmer Account")
            st.caption("* Required fields. Enter either an email address or phone number.")

            with st.form("farmer_registration_form", clear_on_submit=False):

                full_name = st.text_input(
                    "Full Name *",
                    placeholder="Enter your full name"
                )

                email = st.text_input(
                    "Email Address",
                    placeholder="Enter your email address (optional)"
                )

                phone = st.text_input(
                    "Phone Number",
                    placeholder="Enter your phone number (optional)"
                )

                password = st.text_input(
                    "Create Password *",
                    type="password",
                    help=(
                        "At least 8 characters, with one uppercase letter, "
                        "one lowercase letter and one number."
                    )
                )

                confirm_password = st.text_input(
                    "Confirm Password *",
                    type="password"
                )

                preferred_language = st.selectbox(
                    "Preferred Language",
                    ["Kannada", "English", "Telugu", "Tamil", "Hindi"]
                )

                state = st.text_input(
                    "State",
                    value="Karnataka"
                )

                district = st.text_input(
                    "District",
                    placeholder="Enter your district"
                )

                village = st.text_input(
                    "Village",
                    placeholder="Enter your village"
                )

                register_submitted = st.form_submit_button(
                    "Create Farmer Account",
                    use_container_width=True
                )

            if register_submitted:

                clean_name = full_name.strip()
                clean_email = email.strip()
                clean_phone = phone.strip()
                clean_state = state.strip()

                if len(clean_name) < 2:
                    st.warning("Please enter your full name.")

                elif not clean_email and not clean_phone:
                    st.warning(
                        "Please enter either your email address or phone number."
                    )

                elif not password:
                    st.warning("Please create a password.")

                elif password != confirm_password:
                    st.error("Passwords do not match.")

                elif (
                    len(password) < 8
                    or not re.search(r"[A-Z]", password)
                    or not re.search(r"[a-z]", password)
                    or not re.search(r"[0-9]", password)
                ):
                    st.error(
                        "Password must contain at least 8 characters, "
                        "one uppercase letter, one lowercase letter and one number."
                    )

                else:

                    farmer_data = {
                        "full_name": clean_name,
                        "email": clean_email or None,
                        "phone": clean_phone or None,
                        "password": password,
                        "preferred_language": preferred_language,
                        "state": clean_state or "Karnataka",
                        "district": district.strip() or None,
                        "village": village.strip() or None
                    }

                    try:
                        with st.spinner("Creating your farmer account..."):
                            result = register_farmer(farmer_data)

                        st.success(
                            "🎉 Your farmer account has been created successfully!"
                        )

                        st.write(
                            f"**Farmer ID:** {result.get('farmer_id', 'Created')}"
                        )
                        st.write("**Verification status:** Pending")

                        st.info(
                            "Your next step is to log in using your registered "
                            "email or phone number and password. Then open Farm "
                            "Profile to register your farm and upload land photographs "
                            "for verification."
                        )

                    except requests.exceptions.HTTPError as error:
                        try:
                            message = error.response.json().get(
                                "detail", "Registration failed."
                            )
                        except Exception:
                            message = "Registration failed. Please try again."

                        st.error(f"Registration failed: {message}")

                    except requests.exceptions.RequestException:
                        st.error(
                            "Cannot connect to AgriSathi AI backend. "
                            "Your account has not been confirmed as created. "
                            "Please try again when the backend is available."
                        )


# ==========================================
# DASHBOARD
# ==========================================

def show_dashboard():

    try:
        with st.spinner("Loading your farming dashboard..."):
            data = get_dashboard(st.session_state.token)

    except requests.exceptions.HTTPError as error:

        if error.response.status_code == 401:
            st.error("Your session has expired. Please log in again.")
            st.session_state.token = None
            st.session_state.farmer = None
            st.rerun()

        else:
            st.error("Unable to load dashboard.")
        return

    except requests.exceptions.RequestException:
        st.error("Cannot connect to the backend.")
        return

    farmer = data["farmer"]
    farms = data["farms"]
    recent_requests = data["recent_requests"]

    farmer_name = html.escape(
        str(farmer.get("full_name", "Farmer"))
    )

    st.markdown(f"""
    <div class="dashboard-hero">
        <div style="font-size:14px;color:#d8efc8;">
            YOUR FARMING DASHBOARD
        </div>
        <h2>Welcome back, {farmer_name}! 👋</h2>
        <p>
            Your farming information and smart agricultural services
            are ready for you.
        </p>
    </div>
    """, unsafe_allow_html=True)

    # Statistics

    st.markdown(
        '<div class="section-heading">Your Farm Overview</div>',
        unsafe_allow_html=True
    )

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "🚜 Total Farms",
        data["total_farms"]
    )

    col2.metric(
        "✅ Verification",
        "Verified" if farmer["is_verified"] else "Pending"
    )

    col3.metric(
        "🤖 Recent AI Requests",
        len(recent_requests)
    )

    # Farmer details

    st.markdown(
        '<div class="section-heading">👨‍🌾 Farmer Information</div>',
        unsafe_allow_html=True
    )

    with st.container(border=True):

        col1, col2 = st.columns(2)

        with col1:
            st.write("**Farmer ID:**", farmer["id"])
            st.write("**Email:**", farmer.get("email") or "Not provided")
            st.write("**Phone:**", farmer.get("phone") or "Not provided")

        with col2:
            st.write(
                "**Language:**",
                farmer.get("preferred_language", "Not provided")
            )
            st.write(
                "**District:**",
                farmer.get("district") or "Not provided"
            )
            st.write(
                "**Village:**",
                farmer.get("village") or "Not provided"
            )

    # Farms

    st.markdown(
        '<div class="section-heading">🚜 My Farms</div>',
        unsafe_allow_html=True
    )

    if not farms:
        st.info("You have not registered any farms yet.")

    for farm in farms:

        with st.expander(
            f"🌾 {farm['farm_name']}",
            expanded=False
        ):

            col1, col2 = st.columns(2)

            with col1:
                st.write("**Farm ID:**", farm["farm_id"])
                st.write(
                    "**Land Area:**",
                    f"{farm['land_area']} {farm['land_unit']}"
                )
                st.write("**Soil Type:**", farm["soil_type"])

            with col2:
                st.write("**Main Crops:**", farm["main_crops"])
                st.write("**Irrigation:**", farm["irrigation_type"])

            st.write("**Land Photograph Verification**")

            for photo in farm["photos"]:

                st.write(
                    f"Photo {photo['photo_id']}: "
                    f"{photo['status'].upper()}"
                )

                if photo.get("remarks"):
                    st.caption(photo["remarks"])

    # Recent AI activity

    st.markdown(
        '<div class="section-heading">🤖 Recent AI Activity</div>',
        unsafe_allow_html=True
    )

    if not recent_requests:
        st.info("Your recent AI questions will appear here.")

    else:
        for request in recent_requests:

            with st.expander(request["question"]):
                st.write("**Status:**", request["status"])
                st.caption(request["created_at"])


# ==========================================
# PAGE ROUTING
# ==========================================

if selected_page == "Home":

    if st.session_state.token:
        show_dashboard()
    else:
        show_login()


elif selected_page == "Ask AgriSathi AI":

    if st.session_state.token:
        show_ask_ai(
            st.session_state.token,
            st.session_state.farmer
        )
    else:
        st.warning("Please login to use AgriSathi AI.")
        show_login()


elif selected_page == "Crop & Pest":

    if st.session_state.token:
        show_crop_pest_advisory(
            st.session_state.token,
            st.session_state.farmer
        )
    else:
        st.warning("Please login to access Crop & Pest Advisory.")
        show_login()


elif selected_page == "Soil Health":

    if st.session_state.token:
        show_soil_health_advisory(
            st.session_state.token,
            st.session_state.farmer
        )
    else:
        st.warning("Please login to access Soil Health Advisory.")
        show_login()


elif selected_page == "Weather":

    if st.session_state.token:
        show_weather_advisory(
            st.session_state.token,
            st.session_state.farmer
        )
    else:
        st.warning("Please login to access Weather Advisory.")
        show_login()


elif selected_page == "Market Prices":

    if st.session_state.token:
        show_market_price_advisor(
            st.session_state.token
        )
    else:
        st.warning("Please login to access Market Prices.")
        show_login()


elif selected_page == "Government Schemes":

    if st.session_state.token:
        show_government_schemes(
            st.session_state.token,
            st.session_state.farmer
        )
    else:
        st.warning("Please login to access Government Schemes.")
        show_login()


elif selected_page == "Farm Profile":

    if st.session_state.token:
        show_farm_profile(
            st.session_state.token,
            st.session_state.farmer
        )
    else:
        st.warning("Please login to access your Farm Profile.")
        show_login()


elif selected_page == "Admin":

    show_admin_verification()


# ==========================================
# FOOTER
# ==========================================

st.markdown("""
<div class="agri-footer">
    <div style="font-size:22px;">🌱</div>
    <strong style="color:#245b36;">AgriSathi AI</strong>
    <p>Smart Farming • Better Decisions • Better Future</p>
    <p>Supporting farmers with accessible agricultural technology.</p>
</div>
""", unsafe_allow_html=True)
