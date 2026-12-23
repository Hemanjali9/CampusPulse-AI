import logging
import os
import json
import urllib.request

from app.ai.classification_agent import ClassificationAgent
from app.ai.priority_agent import PriorityAgent
from app.ai.duplicate_agent import DuplicateAgent
from app.ai.assignment_agent import AssignmentAgent
from app.ai.recommendation_agent import ResolutionRecommendationAgent
from app.ai.state import ComplaintAIState


class ComplaintOrchestrator:
    def __init__(self):
        self.mode = os.getenv("AI_MODE", "mock").lower()
        self.logger = logging.getLogger(__name__)

    def analyze(self, state: ComplaintAIState):
        errors = []
        try:
            if self.mode == "groq" and os.getenv("GROQ_API_KEY"):
                groq = self._groq_request(state)
                if groq:
                    state["classification"] = groq.get("classification") or ClassificationAgent().run(state)
                    state["priority"] = groq.get("priority") or PriorityAgent().run(state)
                else:
                    raise RuntimeError("Groq returned no usable structured result")
            else:
                state["classification"] = ClassificationAgent().run(state)
                state["priority"] = PriorityAgent().run(state)
            rule_priority = PriorityAgent().run(state)
            if rule_priority["priority"] in {"CRITICAL", "HIGH"}:
                state["priority"] = rule_priority
            state["duplicates"] = DuplicateAgent().run(state)
            state["assignment"] = AssignmentAgent().run(state)
            state["resolution"] = ResolutionRecommendationAgent().run(state)
        except Exception as exc:
            self.logger.exception("AI orchestration failed")
            errors.append("AI orchestration fallback used")
            state.setdefault("classification", {"category": "OTHER", "subcategory": None,
                                                "location": state.get("campus_building"),
                                                "summary": state.get("description", "")[:180]})
            state.setdefault("priority", {"priority": "MEDIUM", "reason": "Safe fallback", "safety_risk": False})
            state.setdefault("duplicates", {"possible_duplicate_ids": [], "similarity_scores": {},
                                             "recommended_action": "ADMIN_REVIEW", "explanation": "Fallback"})
            state.setdefault("assignment", {"department_id": None, "department_name": "General Administration",
                                            "reason": "Safe fallback"})
            state.setdefault("resolution", {"actions": ["Perform initial inspection"],
                                             "explanation": "Advisory fallback"})

        state["analysis_mode"] = "MOCK" if self.mode == "mock" else (
            "GROQ" if not errors else "GROQ_FALLBACK"
        )
        state["combined"] = {
            "classification": state["classification"],
            "priority": state["priority"],
            "duplicates": state["duplicates"],
            "assignment": state["assignment"],
            "resolution": state["resolution"],
        }
        state["errors"] = errors
        return state

    def _groq_request(self, state):
        api_key = os.getenv("GROQ_API_KEY")
        model = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")
        payload = {
            "model": model,
            "messages": [
                {"role": "system", "content":
                 "Return only valid JSON with classification and priority objects. "
                 "Never weaken critical safety rules."},
                {"role": "user", "content": json.dumps({
                    "title": state.get("title"),
                    "description": state.get("description"),
                    "building": state.get("campus_building"),
                })},
            ],
            "temperature": 0,
            "response_format": {"type": "json_object"},
        }
        request = urllib.request.Request(
            "https://api.groq.com/openai/v1/chat/completions",
            data=json.dumps(payload).encode("utf-8"),
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
            },
            method="POST",
        )
        with urllib.request.urlopen(request, timeout=10) as response:
            body = json.loads(response.read().decode("utf-8"))
        content = body["choices"][0]["message"]["content"]
        return json.loads(content)
