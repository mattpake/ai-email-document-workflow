from typing import Literal, Optional

from pydantic import BaseModel


class ReviewDecisionRequest(BaseModel):
    decision: Literal["approve", "reject", "correct"]
    corrected_data: Optional[dict] = None
    note: Optional[str] = None


class ReviewDecisionResponse(BaseModel):
    message_id: str
    decision: str
    routing_state: str
    processing_status: str
    extracted_data: Optional[dict] = None
    note: Optional[str] = None
