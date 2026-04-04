from pydantic import BaseModel


class QueueResponse(BaseModel):
    message_id: str
    queue_status: str
    message: str
