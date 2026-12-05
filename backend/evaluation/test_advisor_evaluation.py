
import pytest

from backend.agriculture.pest_advisor.advisor import get_crop_advice
from backend.agriculture.soil_advisor.advisor import build_soil_advisory
from backend.agriculture.weather.weather_service import get_weather
from backend.agriculture.market_prices.market_service import get_market_prices
from backend.agriculture.government_schemes import advisor as scheme_advisor


# --------------------------------------------------
# 1. PEST ADVISOR EVALUATION
# --------------------------------------------------

def test_pest_advisor_accepts_valid_input():
    prompt = get_crop_advice(
        crop="Tomato",
        symptoms="Yellow leaves and small spots",
        location="Bagepalli"
    )

    assert "Tomato" in prompt
    assert "Yellow leaves" in prompt
    assert "Possible causes" in prompt


def test_pest_advisor_rejects_empty_crop():
    with pytest.raises(ValueError):
        get_crop_advice("", "Yellow leaves")


def test_pest_advisor_rejects_empty_symptoms():
    with pytest.raises(ValueError):
        get_crop_advice("Tomato", "")


def test_pest_advisor_has_safety_rules():
    prompt = get_crop_advice("Tomato", "Leaf spots")

    assert "Do not claim a confirmed disease" in prompt
    assert "Do not invent pesticide names or chemical doses" in prompt
    assert "agricultural expert guidance" in prompt


# --------------------------------------------------
# 2. SOIL ADVISOR EVALUATION
# --------------------------------------------------

def test_soil_advisor_accepts_valid_input():
    prompt = build_soil_advisory(
        crop="Tomato",
        soil_type="Red soil",
        land_area="2 acres",
        soil_ph="6.5",
        language="Kannada"
    )

    assert "Tomato" in prompt
    assert "Red soil" in prompt
    assert "2 acres" in prompt
    assert "Kannada" in prompt


def test_soil_advisor_rejects_empty_crop():
    with pytest.raises(ValueError):
        build_soil_advisory(
            crop="",
            soil_type="Red soil",
            land_area="2 acres"
        )


def test_soil_advisor_rejects_empty_soil_type():
    with pytest.raises(ValueError):
        build_soil_advisory(
            crop="Tomato",
            soil_type="",
            land_area="2 acres"
        )


def test_soil_advisor_has_safety_rules():
    prompt = build_soil_advisory(
        crop="Tomato",
        soil_type="Red soil",
        land_area="2 acres"
    )

    assert "Do not claim exact nutrient deficiencies" in prompt
    assert "Do not invent fertilizer doses" in prompt
    assert "soil test" in prompt.lower()


# --------------------------------------------------
# 3. WEATHER SERVICE INPUT EVALUATION
# --------------------------------------------------

def test_weather_rejects_empty_location():
    with pytest.raises(ValueError):
        get_weather("")


def test_weather_rejects_whitespace_location():
    with pytest.raises(ValueError):
        get_weather("   ")


# --------------------------------------------------
# 4. MARKET PRICE SERVICE INPUT EVALUATION
# --------------------------------------------------

def test_market_rejects_empty_commodity():
    with pytest.raises(ValueError):
        get_market_prices("", "Karnataka", "Chikkaballapur")


def test_market_rejects_empty_state():
    with pytest.raises(ValueError):
        get_market_prices("Tomato", "", "Chikkaballapur")


def test_market_rejects_empty_district():
    with pytest.raises(ValueError):
        get_market_prices("Tomato", "Karnataka", "")


# --------------------------------------------------
# 5. GOVERNMENT SCHEME ADVISOR EVALUATION
# --------------------------------------------------

def test_scheme_advisor_uses_catalogue(monkeypatch):
    fake_catalogue = [
        {
            "name": "Test Agriculture Scheme",
            "category": "Agriculture",
            "description": "Test description",
            "official_website": "https://example.gov.in",
            "verification_required": "Check official eligibility",
            "notes": "Test reference only"
        }
    ]

    monkeypatch.setattr(
        scheme_advisor,
        "get_scheme_catalog",
        lambda state: fake_catalogue
    )

    prompt = scheme_advisor.build_scheme_advisory(
        state="Karnataka",
        district="Chikkaballapur",
        crop="Tomato",
        land_area="2 acres",
        farmer_question="What schemes are available?"
    )

    assert "Test Agriculture Scheme" in prompt
    assert "https://example.gov.in" in prompt


def test_scheme_advisor_rejects_empty_state():
    with pytest.raises(ValueError):
        scheme_advisor.build_scheme_advisory(
            state="",
            district="Chikkaballapur",
            crop="Tomato",
            land_area="2 acres",
            farmer_question="What schemes are available?"
        )


def test_scheme_advisor_rejects_empty_crop():
    with pytest.raises(ValueError):
        scheme_advisor.build_scheme_advisory(
            state="Karnataka",
            district="Chikkaballapur",
            crop="",
            land_area="2 acres",
            farmer_question="What schemes are available?"
        )


def test_scheme_advisor_has_safety_rules(monkeypatch):
    monkeypatch.setattr(
        scheme_advisor,
        "get_scheme_catalog",
        lambda state: []
    )

    prompt = scheme_advisor.build_scheme_advisory(
        state="Karnataka",
        district="Chikkaballapur",
        crop="Tomato",
        land_area="2 acres",
        farmer_question="Am I eligible?"
    )

    assert "Do not invent scheme names" in prompt
    assert "Do not invent subsidy amounts" in prompt
    assert "Never request OTPs, passwords or bank PINs" in prompt
    assert "No matching scheme references are available" in prompt
