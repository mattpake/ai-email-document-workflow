import os
from fastapi import UploadFile
from azure.identity import DefaultAzureCredential
from azure.storage.blob import BlobServiceClient

from app.adapters.storage.base import StorageAdapter


class AzureBlobStorageAdapter(StorageAdapter):
    def __init__(self):
        account_url = os.getenv("AZURE_STORAGE_ACCOUNT_URL")
        container_name = os.getenv("AZURE_STORAGE_CONTAINER_NAME")

        if not account_url:
            raise ValueError("AZURE_STORAGE_ACCOUNT_URL is not set")

        if not container_name:
            raise ValueError("AZURE_STORAGE_CONTAINER_NAME is not set")

        self.container_name = container_name
        self.blob_service_client = BlobServiceClient(
            account_url=account_url,
            credential=DefaultAzureCredential(),
        )

    def save_file(self, message_id: str, file: UploadFile) -> str:
        safe_filename = file.filename or "uploaded_file"
        blob_name = f"{message_id}/{safe_filename}"

        blob_client = self.blob_service_client.get_blob_client(
            container=self.container_name,
            blob=blob_name,
        )

        file.file.seek(0)
        blob_client.upload_blob(file.file, overwrite=True)

        return blob_client.url
