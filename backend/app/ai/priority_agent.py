CRITICAL_TERMS = (
    "burning smell", "smoke", "fire", "electrical fire", "sparking",
    "live wire", "gas leak", "explosion",
)
HIGH_TERMS = (
    "injury", "injured", "danger", "hazard", "slip", "flood",
    "falling", "short circuit", "unconscious",
)


class PriorityAgent:
    def run(self, state):
        text = f"{state.get('title', '')} {state.get('description', '')}".lower()
        if any(term in text for term in CRITICAL_TERMS):
            return {
                "priority": "CRITICAL",
                "reason": "Rule-based emergency safeguard detected an immediate safety risk.",
                "safety_risk": True,
            }
        if any(term in text for term in HIGH_TERMS):
            return {
                "priority": "HIGH",
                "reason": "Rule-based safeguard detected a potentially hazardous condition.",
                "safety_risk": True,
            }
        if "broken" in text or "damage" in text:
            priority = "MEDIUM"
        else:
            priority = "LOW"
        return {
            "priority": priority,
            "reason": "Severity was estimated from the complaint description.",
            "safety_risk": False,
        }
