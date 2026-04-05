from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.db import get_db
from app.schemas.queue import QueueResponse
from app.services.email_store import get_email_by_message_id, update_email_by_message_id
from app.services.audit_log_service import add_audit_log
from app.adapters.queue import get_queue_adapter

router = APIRouter(prefix="/queue", tags=["queue"])


@router.post("/{message_id}/enqueue", response_model=QueueResponse)
def enqueue_document(message_id: str, db: Session = Depends(get_db)):
    email = get_email_by_message_id(db, message_id)

    if not email:
        raise HTTPException(status_code=404, detail="Email not found")

    queue_adapter = get_queue_adapter()
    queue_result = queue_adapter.enqueue(message_id)

    updated = update_email_by_message_id(
        db,
        message_id,
        {
            "queue_status": queue_result["queue_status"],
        },
    )

    add_audit_log(
        db,
        message_id,
        "queue_enqueue",
        "success",
        "Document added to processing queue",
    )

    return QueueResponse(
        message_id=updated.message_id,
        queue_status=updated.queue_status,
        message=queue_result["message"],
    )
