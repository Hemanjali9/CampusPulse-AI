from app.storage.repository_factory import RepositoryFactory
from app.utils.helpers import new_id, utc_now


class NotificationService:
    def __init__(self):
        self.notifications = RepositoryFactory.notifications()

    def create(self, user_id, title, message, type="GENERAL"):
        return self.notifications.create({
            "id": new_id("NOT"),
            "user_id": user_id,
            "title": title,
            "message": message,
            "type": type,
            "read": False,
            "created_at": utc_now(),
        })

    def list_for_user(self, user_id):
        return self.notifications.list_for_user(user_id)

    def mark_read(self, notification_id, user_id):
        notification = self.notifications.get(notification_id)
        if not notification or notification["user_id"] != user_id:
            return None
        return self.notifications.update(notification_id, {"read": True})

    def mark_all_read(self, user_id):
        count = 0
        for notification in self.notifications.list_for_user(user_id):
            if not notification["read"]:
                self.notifications.update(notification["id"], {"read": True})
                count += 1
        return count
