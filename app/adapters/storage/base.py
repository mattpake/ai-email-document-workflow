from abc import ABC, abstractmethod
from fastapi import UploadFile


class StorageAdapter(ABC):
    @abstractmethod
    def save_file(self, message_id: str, file: UploadFile) -> str:
        pass
