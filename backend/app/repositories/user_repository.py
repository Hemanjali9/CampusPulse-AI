from app.repositories.base_repository import BaseRepository
from app.storage.in_memory.user_store import USER_STORE


class UserRepository(BaseRepository):
    def get(self, item_id):
        with USER_STORE.lock:
            return USER_STORE.users.get(item_id)

    def get_by_email(self, email):
        with USER_STORE.lock:
            return next((u for u in USER_STORE.users.values() if u["email"].lower() == email.lower()), None)

    def get_by_student_id(self, student_id):
        with USER_STORE.lock:
            return next((u for u in USER_STORE.users.values() if u.get("student_id") == student_id), None)

    def list(self, **filters):
        with USER_STORE.lock:
            users = list(USER_STORE.users.values())
        for key, value in filters.items():
            if value is not None:
                users = [u for u in users if str(u.get(key, "")).lower() == str(value).lower()]
        return users

    def create(self, item):
        with USER_STORE.lock:
            USER_STORE.users[item["id"]] = item
        return item

    def update(self, item_id, changes):
        with USER_STORE.lock:
            if item_id not in USER_STORE.users:
                return None
            USER_STORE.users[item_id].update(changes)
            return USER_STORE.users[item_id]
