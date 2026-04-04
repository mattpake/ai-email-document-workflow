from pydantic import BaseModel
from typing import Optional


class ReviewItem(BaseModel):
    sender: str
    subject: str
    message_id: str
    processing_status: str
    document_type: Optional[str] = None
    routing_state: Optional[str] = None
