import os
import shutil
from fastapi import UploadFile

from app.adapters.storage.base import StorageAdapter

UPLOAD_DIR = "storage/uploads"


class LocalStorageAdapter(StorageAdapter):
    def save_file(self, message_id: str, file: UploadFile) -> str:
        os.makedirs(UPLOAD_DIR, exist_ok=True)

        safe_filename = file.filename or "uploaded_file"
        target_filename = f"{message_id}_{safe_filename}"
        target_path = os.path.join(UPLOAD_DIR, target_filename)

        with open(target_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        return target_path
