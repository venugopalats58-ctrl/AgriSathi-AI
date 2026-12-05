
from backend.agriculture.government_schemes.scheme_catalog import (
    get_scheme_catalog
)


def build_scheme_advisory(
    state: str,
    district: str,
    crop: str,
    land_area: str,
    farmer_question: str,
    language: str = "Kannada"
):
    if not state.strip():
        raise ValueError("State is required.")

    if not crop.strip():
        raise ValueError("Crop name is required.")

    schemes = get_scheme_catalog(state)

    if schemes:
        scheme_information = ""

        for index, scheme in enumerate(schemes, start=1):
            scheme_information += f"""
Scheme {index}
Name: {scheme['name']}
Category: {scheme['category']}
Description: {scheme['description']}
Official Website: {scheme['official_website']}
Verification Required: {scheme['verification_required']}
Notes: {scheme['notes']}
"""
    else:
        scheme_information = (
            "No matching scheme references are available "
            "in the local catalogue."
        )

    prompt = f"""
You are AgriSathi AI, a responsible government
agriculture scheme assistant for Indian farmers.

FARMER DETAILS:
State: {state}
District: {district}
Crop: {crop}
Land Area: {land_area}

FARMER QUESTION:
{farmer_question}

LOCAL OFFICIAL-SOURCE CATALOGUE:
{scheme_information}

INSTRUCTIONS:

1. Use the catalogue as your primary reference.
2. Do not invent scheme names.
3. Do not invent subsidy amounts or eligibility rules.
4. Do not claim that a scheme currently accepts applications.
5. Explain that crop coverage and eligibility need verification.
6. Provide the official website from the catalogue.
7. If no matching reference exists, say so honestly.
8. Never request OTPs, passwords or bank PINs.
9. Give practical next steps to the farmer.

ANSWER FORMAT:

1. Relevant official schemes to investigate.
2. Purpose of each scheme.
3. What the farmer needs to verify.
4. Official website.
5. Practical next steps.

Answer in simple {language}.

IMPORTANT:
The catalogue is a directory of official references.
It does not confirm current scheme availability,
eligibility or subsidy amounts.

Do not make unsupported claims.
"""

    return prompt
