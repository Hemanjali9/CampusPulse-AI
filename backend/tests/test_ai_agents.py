from app.ai.priority_agent import PriorityAgent
from app.ai.classification_agent import ClassificationAgent
from app.ai.duplicate_agent import DuplicateAgent
from app.ai.assignment_agent import AssignmentAgent
from app.ai.recommendation_agent import ResolutionRecommendationAgent
from app.ai.orchestrator import ComplaintOrchestrator


def test_critical_safety_rule():
    result = PriorityAgent().run({
        "title": "Burning smell",
        "description": "Electrical burning smell and smoke near lab",
    })
    assert result["priority"] == "CRITICAL"
    assert result["safety_risk"] is True


def test_mock_orchestration():
    state = ComplaintOrchestrator().analyze({
        "complaint_id": "CMP-TEST",
        "title": "Broken wifi",
        "description": "The wifi network is unavailable",
        "campus_building": "Library",
    })
    assert state["analysis_mode"] == "MOCK"
    assert state["classification"]["category"] == "WIFI_NETWORK"
    assert state["duplicates"]["recommended_action"]
