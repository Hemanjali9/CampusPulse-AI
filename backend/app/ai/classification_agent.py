from app.utils.constants import CATEGORIES


class ClassificationAgent:
    def run(self, state):
        text = f"{state.get('title', '')} {state.get('description', '')}".lower()
        category = "OTHER"
        keyword_categories = {
            "WIFI_NETWORK": ("wifi", "internet", "network"),
            "ELECTRICITY": ("electric", "power", "wire", "spark"),
            "WATER_SUPPLY": ("water", "leak", "pipe"),
            "HOSTEL": ("hostel", "dorm", "room"),
            "LIBRARY": ("library", "book"),
            "LABORATORY": ("lab", "laboratory"),
            "CLASSROOM": ("classroom", "lecture", "projector"),
            "TRANSPORT": ("bus", "transport", "shuttle"),
            "CLEANLINESS": ("garbage", "clean", "waste", "dirty"),
            "SECURITY": ("security", "theft", "unsafe"),
            "ADMINISTRATION": ("fee", "admission", "certificate"),
        }
        for candidate, keywords in keyword_categories.items():
            if candidate in CATEGORIES and any(word in text for word in keywords):
                category = candidate
                break
        description = state.get("description", "")
        summary = " ".join(description.split())[:180]
        return {
            "category": category,
            "subcategory": None,
            "location": state.get("campus_building"),
            "summary": summary,
        }
