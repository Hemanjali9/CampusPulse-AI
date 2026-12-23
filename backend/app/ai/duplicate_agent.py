import re
from app.storage.in_memory.complaint_store import COMPLAINT_STORE


def tokens(text):
    return set(re.findall(r"[a-z0-9]+", text.lower()))


class DuplicateAgent:
    def run(self, state):
        source = tokens(f"{state.get('title', '')} {state.get('description', '')}")
        matches = []
        scores = {}
        with COMPLAINT_STORE.lock:
            complaints = list(COMPLAINT_STORE.complaints.values())
        for complaint in complaints:
            if complaint["id"] == state.get("complaint_id"):
                continue
            if complaint["status"] in {"RESOLVED", "CLOSED", "REJECTED"}:
                continue
            target = tokens(f"{complaint['title']} {complaint['description']}")
            if not source or not target:
                score = 0.0
            else:
                score = len(source & target) / len(source | target)
            if score >= 0.35:
                matches.append(complaint["id"])
                scores[complaint["id"]] = round(score, 3)
        if not matches:
            action = "CREATE_NEW_GROUP"
            explanation = "No sufficiently similar active complaint was found."
        elif len(matches) == 1 and max(scores.values()) >= 0.55:
            action = "LINK_EXISTING_GROUP"
            explanation = "A strong semantic overlap was found; administrator approval is still recommended."
        else:
            action = "ADMIN_REVIEW"
            explanation = "Potential matches require administrator review."
        return {
            "possible_duplicate_ids": matches,
            "similarity_scores": scores,
            "recommended_action": action,
            "explanation": explanation,
        }
