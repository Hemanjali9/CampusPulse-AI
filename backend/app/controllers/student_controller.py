from app.storage.repository_factory import RepositoryFactory


class StudentController:
    def __init__(self):
        self.users = RepositoryFactory.users()
