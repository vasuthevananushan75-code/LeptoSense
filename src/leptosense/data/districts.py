DISTRICTS = [
    {"name": "Colombo", "province": "Western"},
    {"name": "Gampaha", "province": "Western"},
    {"name": "Kalutara", "province": "Western"},
    {"name": "Kandy", "province": "Central"},
    {"name": "Matale", "province": "Central"},
    {"name": "Nuwara Eliya", "province": "Central"},
    {"name": "Galle", "province": "Southern"},
    {"name": "Matara", "province": "Southern"},
    {"name": "Hambantota", "province": "Southern"},
    {"name": "Jaffna", "province": "Northern"},
    {"name": "Kilinochchi", "province": "Northern"},
    {"name": "Mannar", "province": "Northern"},
    {"name": "Mullaitivu", "province": "Northern"},
    {"name": "Vavuniya", "province": "Northern"},
    {"name": "Batticaloa", "province": "Eastern"},
    {"name": "Ampara", "province": "Eastern"},
    {"name": "Trincomalee", "province": "Eastern"},
    {"name": "Kurunegala", "province": "North Western"},
    {"name": "Puttalam", "province": "North Western"},
    {"name": "Anuradhapura", "province": "North Central"},
    {"name": "Polonnaruwa", "province": "North Central"},
    {"name": "Badulla", "province": "Uva"},
    {"name": "Monaragala", "province": "Uva"},
    {"name": "Ratnapura", "province": "Sabaragamuwa"},
    {"name": "Kegalle", "province": "Sabaragamuwa"},
]


def get_district_names():
    return [district["name"] for district in DISTRICTS]


def get_districts_by_province(province: str):
    return [
        district
        for district in DISTRICTS
        if district["province"].casefold() == province.casefold()
    ]
