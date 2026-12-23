from collections import Counter
from datetime import datetime

from app.storage.repository_factory import RepositoryFactory


class AnalyticsService:
    def __init__(self):
        self.complaints = RepositoryFactory.complaints()

    def dashboard(self):
        complaints = self.complaints.list()
        resolved = [c for c in complaints if c["status"] in {"RESOLVED", "CLOSED"}]
        pending = [c for c in complaints if c["status"] not in {"RESOLVED", "CLOSED", "REJECTED"}]
        critical = [c for c in complaints if c["priority"] == "CRITICAL"]
        ratings = [c["feedback"]["rating"] for c in complaints
                   if c.get("feedback") and isinstance(c["feedback"].get("rating"), int)]
        return {
            "total_complaints": len(complaints),
            "resolved_complaints": len(resolved),
            "pending_complaints": len(pending),
            "critical_complaints": len(critical),
            "student_satisfaction": round(sum(ratings) / len(ratings), 2) if ratings else None,
        }

    def analytics(self):
        complaints = self.complaints.list()
        categories = Counter(c["category"] for c in complaints)
        buildings = Counter(c.get("campus_building") or "UNKNOWN" for c in complaints)
        departments = Counter(c.get("assigned_department") or "UNASSIGNED" for c in complaints)
        resolution_times = []
        for c in complaints:
            if c.get("resolved_at"):
                resolution_times.append((c["resolved_at"] - c["created_at"]).total_seconds() / 3600)
        return {
            "total_complaints": len(complaints),
            "complaints_by_category": dict(categories),
            "complaints_by_building": dict(buildings),
            "complaints_by_department": dict(departments),
            "average_resolution_time_hours": round(sum(resolution_times) / len(resolution_times), 2)
            if resolution_times else None,
            "overdue_complaints": sum(1 for c in complaints if c.get("escalations")),
        }

    def heatmap(self):
        result = {}
        for complaint in self.complaints.list():
            location = complaint.get("campus_building") or "UNKNOWN"
            bucket = result.setdefault(location, {"count": 0, "severity": {"LOW": 0, "MEDIUM": 0,
                                                                            "HIGH": 0, "CRITICAL": 0}})
            bucket["count"] += 1
            bucket["severity"][complaint["priority"]] += 1
        return [{"campus_building": location, **data} for location, data in result.items()]
