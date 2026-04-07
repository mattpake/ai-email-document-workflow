from pydantic import BaseModel


class AttachmentUploadResponse(BaseModel):
    message_id: str
    filename: str
    raw_file_location: str
    message: str
