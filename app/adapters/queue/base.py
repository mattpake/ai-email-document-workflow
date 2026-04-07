from abc import ABC, abstractmethod


class QueueAdapter(ABC):
    @abstractmethod
    def enqueue(self, message_id: str) -> dict:
        pass

    @abstractmethod
    def receive_one(self):
        pass

    @abstractmethod
    def complete(self, message):
        pass
