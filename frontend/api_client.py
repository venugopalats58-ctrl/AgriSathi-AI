
import os
import requests
import streamlit as st


# ==========================================
# API CONFIGURATION
# ==========================================

# Read API URL from Streamlit Cloud secrets.
# If unavailable, use environment variable.
# Otherwise, use the local backend URL.

try:
    API_BASE_URL = st.secrets["API_BASE_URL"]
except Exception:
    API_BASE_URL = os.getenv(
        "API_BASE_URL",
        "http://127.0.0.1:8000"
    )

API_BASE_URL = API_BASE_URL.rstrip("/")


# ==========================================
# FARMER AUTHENTICATION
# ==========================================

def login_farmer(identifier, password):
    response = requests.post(
        f"{API_BASE_URL}/auth/login",
        json={
            "identifier": identifier,
            "password": password
        },
        timeout=30
    )
    response.raise_for_status()
    return response.json()


def register_farmer(farmer_data):
    response = requests.post(
        f"{API_BASE_URL}/auth/register",
        json=farmer_data,
        timeout=30
    )
    response.raise_for_status()
    return response.json()


# ==========================================
# FARMER DASHBOARD
# ==========================================

def get_dashboard(token):
    response = requests.get(
        f"{API_BASE_URL}/farmer/dashboard",
        headers={
            "Authorization": f"Bearer {token}"
        },
        timeout=30
    )
    response.raise_for_status()
    return response.json()


# ==========================================
# AGRICULTURE AI
# ==========================================

def ask_agriculture_ai(token, question, language):
    response = requests.post(
        f"{API_BASE_URL}/farmer/ask",
        headers={
            "Authorization": f"Bearer {token}"
        },
        json={
            "question": question,
            "language": language
        },
        timeout=240
    )
    response.raise_for_status()
    return response.json()


# ==========================================
# CHAT HISTORY
# ==========================================

def get_history(token, limit=10, offset=0):
    response = requests.get(
        f"{API_BASE_URL}/farmer/history",
        headers={
            "Authorization": f"Bearer {token}"
        },
        params={
            "limit": limit,
            "offset": offset
        },
        timeout=30
    )
    response.raise_for_status()
    return response.json()


# ==========================================
# MARKET PRICES
# ==========================================

def get_market_prices(token, commodity, state, district):
    response = requests.get(
        f"{API_BASE_URL}/farmer/market-prices/",
        headers={
            "Authorization": f"Bearer {token}"
        },
        params={
            "commodity": commodity,
            "state": state,
            "district": district
        },
        timeout=120
    )
    response.raise_for_status()
    return response.json()
