from abc import ABC, abstractmethod


class BaseRepository(ABC):
    @abstractmethod
    def get(self, item_id):
        pass

    @abstractmethod
    def list(self, **filters):
        pass

    @abstractmethod
    def create(self, item):
        pass

    @abstractmethod
    def update(self, item_id, changes):
        pass
