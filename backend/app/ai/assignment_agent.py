DEPARTMENT_MAP = {
    "WIFI_NETWORK": "IT Services",
    "ELECTRICITY": "Electrical Maintenance",
    "WATER_SUPPLY": "Civil Maintenance",
    "HOSTEL": "Hostel Administration",
    "LABORATORY": "Laboratory Management",
    "CLASSROOM": "Facilities",
    "LIBRARY": "Library Administration",
    "TRANSPORT": "Transport Office",
    "CLEANLINESS": "Housekeeping",
    "SECURITY": "Campus Security",
    "ADMINISTRATION": "Administration",
    "OTHER": "General Administration",
}


class AssignmentAgent:
    def run(self, state):
        category = state.get("classification", {}).get("category", "OTHER")
        department_name = DEPARTMENT_MAP.get(category, "General Administration")
        return {
            "department_name": department_name,
            "department_id": None,
            "reason": f"The complaint category {category} maps to {department_name}.",
        }
