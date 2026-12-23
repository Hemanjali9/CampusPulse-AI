from app.storage.repository_factory import RepositoryFactory
from app.utils.helpers import utc_now


class AssignmentService:
    def __init__(self):
        self.complaints = RepositoryFactory.complaints()
        self.users = RepositoryFactory.users()

    def assign(self, complaint_id, department_id, staff_id, actor_id, reassign=False):
        complaint = self.complaints.get(complaint_id)
        if not complaint:
            return None
        if staff_id:
            staff = self.users.get(staff_id)
            if not staff or staff["role"] != "STAFF" or staff["status"] != "ACTIVE":
                raise ValueError("INVALID_STAFF")
            if staff.get("department_id") != department_id:
                raise ValueError("STAFF_DEPARTMENT_MISMATCH")
        complaint["assigned_department"] = department_id
        complaint["assigned_staff"] = staff_id
        complaint["updated_at"] = utc_now()
        from app.services.complaint_service import ComplaintService
        service = ComplaintService()

        if complaint["status"] in {"RESOLVED", "CLOSED"} and reassign:
            service.change_status(
                complaint_id,
                "REOPENED",
                actor_id,
                "Complaint reopened for reassignment",
            )
            complaint = service.get(complaint_id)

        if complaint["status"] == "REOPENED":
            service.change_status(
                complaint_id,
                "UNDER_REVIEW",
                actor_id,
                "Complaint returned to administrator review",
            )
            complaint = service.get(complaint_id)
        elif complaint["status"] == "SUBMITTED":
            service.change_status(
                complaint_id,
                "UNDER_REVIEW",
                actor_id,
                "Complaint entered administrator review",
            )
            complaint = service.get(complaint_id)

        if complaint["status"] == "UNDER_REVIEW":
            complaint = service.change_status(
                complaint_id,
                "ASSIGNED",
                actor_id,
                "Complaint assigned by administrator",
            )

        return complaint
