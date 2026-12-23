class ResolutionRecommendationAgent:
    def run(self, state):
        category = state.get("classification", {}).get("category", "OTHER")
        recommendations = {
            "ELECTRICITY": ["De-energize the affected circuit", "Arrange inspection by an electrician"],
            "WATER_SUPPLY": ["Isolate the leak", "Inspect pipes and drainage", "Place a slip warning"],
            "WIFI_NETWORK": ["Verify network hardware", "Check access-point logs", "Retest connectivity"],
            "HOSTEL": ["Inspect the room", "Coordinate with hostel administration"],
            "CLEANLINESS": ["Dispatch housekeeping", "Clean and sanitize the area"],
            "SECURITY": ["Notify campus security", "Preserve any relevant evidence"],
        }
        actions = recommendations.get(category, ["Perform an initial inspection", "Document findings"])
        return {
            "actions": actions,
            "explanation": "Recommendations are advisory and require authorized staff review.",
        }
