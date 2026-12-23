from datetime import datetime

from app.ai.orchestrator import ComplaintOrchestrator
from app.storage.repository_factory import RepositoryFactory
from app.utils.constants import VALID_TRANSITIONS
from app.utils.helpers import iso, new_id, utc_now


class ComplaintService:
    def __init__(self):
        self.complaints = RepositoryFactory.complaints()
        self.notifications = __import__(
            "app.services.notification_service", fromlist=["NotificationService"]
        ).NotificationService()

    def create(self, student_id, data):
        now = utc_now()
        complaint = {
            "id": new_id("CMP"),
            "student_id": student_id,
            "title": data["title"],
            "description": data["description"],
            "category": data["category"],
            "subcategory": data.get("subcategory"),
            "campus_building": data.get("campus_building"),
            "floor": data.get("floor"),
            "room_number": data.get("room_number"),
            "priority": "MEDIUM",
            "status": "SUBMITTED",
            "image_references": data.get("image_references", []),
            "created_at": now,
            "updated_at": now,
            "assigned_department": None,
            "assigned_staff": None,
            "duplicate_group_id": None,
            "ai_analysis": None,
            "resolution_notes": None,
            "resolved_at": None,
            "history": [{
                "status": "SUBMITTED",
                "changed_at": now,
                "changed_by": student_id,
                "reason": "Complaint submitted",
            }],
            "feedback": None,
        }
        self.complaints.create(complaint)
        ai = ComplaintOrchestrator().analyze({
            "complaint_id": complaint["id"],
            "title": complaint["title"],
            "description": complaint["description"],
            "category_hint": complaint["category"],
            "campus_building": complaint["campus_building"],
        })
        complaint["category"] = ai["classification"]["category"]
        complaint["subcategory"] = ai["classification"]["subcategory"]
        complaint["priority"] = ai["priority"]["priority"]
        complaint["ai_analysis"] = ai["combined"]
        complaint["ai_analysis"]["analysis_mode"] = ai["analysis_mode"]
        complaint["ai_analysis"]["errors"] = ai["errors"]
        complaint["updated_at"] = utc_now()
        self.complaints.update(complaint["id"], complaint)
        return complaint

    def get(self, complaint_id):
        return self.complaints.get(complaint_id)

    def list(self, **filters):
        return self.complaints.list(**filters)

    def change_status(self, complaint_id, new_status, actor_id, reason=None):
        complaint = self.complaints.get(complaint_id)
        if not complaint:
            return None
        new_status = new_status.upper()
        if new_status not in VALID_TRANSITIONS.get(complaint["status"], set()):
            raise ValueError("INVALID_STATUS_TRANSITION")
        now = utc_now()
        complaint["status"] = new_status
        complaint["updated_at"] = now
        if new_status == "RESOLVED":
            complaint["resolved_at"] = now
        complaint["history"].append({
            "status": new_status,
            "changed_at": now,
            "changed_by": actor_id,
            "reason": reason or f"Status changed to {new_status}",
        })
        return self.complaints.update(complaint_id, complaint)

    def reopen(self, complaint_id, actor_id, reason):
        complaint = self.complaints.get(complaint_id)
        if not complaint:
            return None
        if complaint["status"] not in {"RESOLVED", "CLOSED"}:
            raise ValueError("COMPLAINT_NOT_REOPENABLE")
        return self.change_status(complaint_id, "REOPENED", actor_id, reason)

    def add_feedback(self, complaint_id, student_id, rating, comment):
        complaint = self.complaints.get(complaint_id)
        if not complaint or complaint["student_id"] != student_id:
            return None
        if complaint["status"] != "RESOLVED":
            raise ValueError("COMPLAINT_NOT_RESOLVED")
        complaint["feedback"] = {"rating": rating, "comment": comment, "submitted_at": utc_now()}
        return self.complaints.update(complaint_id, complaint)

    def confirm_resolution(self, complaint_id, student_id):
        complaint = self.complaints.get(complaint_id)
        if not complaint or complaint["student_id"] != student_id:
            return None
        if complaint["status"] != "RESOLVED":
            raise ValueError("COMPLAINT_NOT_RESOLVED")
        complaint["student_confirmed_resolution"] = True
        complaint["updated_at"] = utc_now()
        return self.complaints.update(complaint_id, complaint)
