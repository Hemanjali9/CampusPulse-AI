from app.services.complaint_service import ComplaintService


class StaffController:
    def __init__(self):
        self.service = ComplaintService()
