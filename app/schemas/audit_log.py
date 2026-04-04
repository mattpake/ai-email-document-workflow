from pydantic import BaseModel
from typing import Optional


class AuditLogRecord(BaseModel):
    id: int
    message_id: str
    step: str
    status: str
    detail: Optional[str] = None
