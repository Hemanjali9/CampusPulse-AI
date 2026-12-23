from app.repositories.user_repository import UserRepository
from app.repositories.complaint_repository import ComplaintRepository
from app.repositories.department_repository import DepartmentRepository
from app.repositories.notification_repository import NotificationRepository


class RepositoryFactory:
    @staticmethod
    def users():
        return UserRepository()

    @staticmethod
    def complaints():
        return ComplaintRepository()

    @staticmethod
    def departments():
        return DepartmentRepository()

    @staticmethod
    def notifications():
        return NotificationRepository()
