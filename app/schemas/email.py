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
    document_type: Optional[str] = None
    review_required: bool
