from fastapi import UploadFile

from app.adapters.storage.base import StorageAdapter


class AzureBlobStorageAdapter(StorageAdapter):
    def save_file(self, message_id: str, file: UploadFile) -> str:
        raise NotImplementedError(
            "AzureBlobStorageAdapter is a skeleton placeholder. "
            "Implement upload to Azure Blob Storage here."
        )
