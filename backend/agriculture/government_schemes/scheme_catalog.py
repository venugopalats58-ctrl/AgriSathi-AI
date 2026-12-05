
SCHEME_CATALOG = [
    {
        "name": "PM-KISAN",
        "category": "Farmer income support",
        "state": "All India",
        "official_website": "https://pmkisan.gov.in/",
        "description": (
            "Income support scheme for eligible farmer families."
        ),
        "verification_required": True,
        "notes": (
            "Check current eligibility, exclusions and payment "
            "status on the official portal."
        )
    },
    {
        "name": "Pradhan Mantri Fasal Bima Yojana (PMFBY)",
        "category": "Crop insurance",
        "state": "All India",
        "official_website": "https://pmfby.gov.in/",
        "description": (
            "Crop insurance scheme for eligible notified crops."
        ),
        "verification_required": True,
        "notes": (
            "Verify notified crops, insurance units, enrollment "
            "dates and current state rules."
        )
    },
    {
        "name": "Pradhan Mantri Krishi Sinchayee Yojana (PMKSY)",
        "category": "Irrigation",
        "state": "All India",
        "official_website": "https://pmksy.gov.in/",
        "description": (
            "Government programme supporting irrigation development."
        ),
        "verification_required": True,
        "notes": (
            "Check the applicable component and current state "
            "implementation guidelines."
        )
    },
    {
        "name": "Karnataka Agriculture Department - Raitamitra",
        "category": "State agriculture services",
        "state": "Karnataka",
        "official_website": "https://raitamitra.karnataka.gov.in/",
        "description": (
            "Official Karnataka agriculture department portal "
            "for agricultural information and services."
        ),
        "verification_required": True,
        "notes": (
            "Check current state schemes, eligibility and "
            "application procedures through official channels."
        )
    }
]


def get_scheme_catalog(state: str = "India"):
    state = state.strip().lower()

    results = []

    for scheme in SCHEME_CATALOG:
        if (
            scheme["state"].lower() == "all india"
            or scheme["state"].lower() == state
        ):
            results.append(scheme)

    return results
