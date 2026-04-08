from pydantic import BaseModel
from typing import Any


class EmailIntakeRequest(BaseModel):
    sender: str
    subject: str
    message_id: str
    attachment_names: list[str]


class EmailIntakeResponse(BaseModel):
    status: str
    message: str
    message_id: str


class EmailRecord(BaseModel):
    sender: str
    subject: str
    message_id: str
    attachment_names: list[str]
    processing_status: str
    queue_status: str
    document_type: str | None = None
    review_required: bool
    routing_state: str | None = None
    validation_result: dict[str, Any] | None = None
    extracted_data: dict[str, Any] | None = None
    raw_extracted_text: str | None = None
    raw_file_location: str | None = None
    retry_count: int | None = None
    last_error: str | None = None
