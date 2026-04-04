from pydantic import BaseModel
from typing import List, Optional


class EmailIntakeRequest(BaseModel):
    sender: str
    subject: str
    message_id: str
    attachment_names: List[str]


class EmailIntakeResponse(BaseModel):
    status: str
    message: str
    message_id: str


class EmailRecord(BaseModel):
    sender: str
    subject: str
    message_id: str
    attachment_names: List[str]
    processing_status: str
    queue_status: Optional[str] = None
    document_type: Optional[str] = None
    review_required: bool
    routing_state: Optional[str] = None
    validation_result: Optional[dict] = None
    extracted_data: Optional[dict] = None
    raw_extracted_text: Optional[str] = None
    raw_file_location: Optional[str] = None
