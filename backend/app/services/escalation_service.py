from datetime import timedelta

from app.storage.repository_factory import RepositoryFactory
from app.services.notification_service import NotificationService
from app.utils.helpers import utc_now


SLA_HOURS = {"CRITICAL": 1, "HIGH": 6, "MEDIUM": 24, "LOW": 72}


class EscalationService:
    def __init__(self):
        self.complaints = RepositoryFactory.complaints()
        self.users = RepositoryFactory.users()
        self.notifications = NotificationService()

    def run(self):
        escalations = []
        for complaint in self.complaints.list():
            if complaint["status"] in {"RESOLVED", "CLOSED", "REJECTED"}:
                continue
            existing = complaint.get("escalations", [])
            if existing:
                continue
            age = utc_now() - complaint["created_at"]
            sla = timedelta(hours=SLA_HOURS.get(complaint["priority"], 72))
            overdue = complaint["priority"] == "CRITICAL" or age >= sla
            if overdue:
                admins = self.users.list(role="ADMIN")
                item = {
                    "complaint_id": complaint["id"],
                    "priority": complaint["priority"],
                    "reason": "CRITICAL complaint immediate alert" if complaint["priority"] == "CRITICAL"
                              else "Response SLA exceeded",
                    "created_at": utc_now(),
                    "resolved": False,
                }
                complaint["escalations"] = [item]
                for admin in admins:
                    self.notifications.create(admin["id"], "Complaint escalation",
                                              f"Complaint {complaint['id']} requires escalation",
                                              "ESCALATION")
                self.complaints.update(complaint["id"], complaint)
                escalations.append(item)
        return escalations
