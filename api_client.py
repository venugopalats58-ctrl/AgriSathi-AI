
import requests

API_BASE_URL = "http://127.0.0.1:8000"


def login_farmer(identifier, password):
    url = f"{API_BASE_URL}/auth/login"

    response = requests.post(
        url,
        json={
            "identifier": identifier,
            "password": password
        },
        timeout=30
    )

    response.raise_for_status()
    return response.json()


def register_farmer(farmer_data):
    url = f"{API_BASE_URL}/auth/register"

    response = requests.post(
        url,
        json=farmer_data,
        timeout=30
    )

    response.raise_for_status()
    return response.json()


def get_dashboard(token):
    url = f"{API_BASE_URL}/farmer/dashboard"

    response = requests.get(
        url,
        headers={"Authorization": f"Bearer {token}"},
        timeout=30
    )

    response.raise_for_status()
    return response.json()


def ask_agriculture_ai(token, question, language):
    url = f"{API_BASE_URL}/farmer/ask"

    response = requests.post(
        url,
        headers={"Authorization": f"Bearer {token}"},
        json={
            "question": question,
            "language": language
        },
        timeout=600 
    )

    response.raise_for_status()
    return response.json()


def get_history(token, limit=10, offset=0):
    url = f"{API_BASE_URL}/farmer/history"

    response = requests.get(
        url,
        headers={"Authorization": f"Bearer {token}"},
        params={
            "limit": limit,
            "offset": offset
        },
        timeout=30
    )

    response.raise_for_status()
    return response.json()
