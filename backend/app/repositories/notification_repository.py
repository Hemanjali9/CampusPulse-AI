import threading


class NotificationStore:
    def __init__(self):
        self.notifications = {}
        self.lock = threading.RLock()


NOTIFICATION_STORE = NotificationStore()


class NotificationRepository:
    def create(self, notification):
        with NOTIFICATION_STORE.lock:
            NOTIFICATION_STORE.notifications[notification["id"]] = notification
        return notification

    def list_for_user(self, user_id):
        with NOTIFICATION_STORE.lock:
            return [n for n in NOTIFICATION_STORE.notifications.values() if n["user_id"] == user_id]

    def get(self, notification_id):
        with NOTIFICATION_STORE.lock:
            return NOTIFICATION_STORE.notifications.get(notification_id)

    def update(self, notification_id, changes):
        with NOTIFICATION_STORE.lock:
            notification = NOTIFICATION_STORE.notifications.get(notification_id)
            if notification:
                notification.update(changes)
            return notification
