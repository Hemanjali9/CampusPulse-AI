from app.services.complaint_service import ComplaintService


class ComplaintController:
    def __init__(self):
        self.service = ComplaintService()
