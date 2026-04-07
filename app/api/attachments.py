from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from sqlalchemy.orm import Session

from app.adapters.queue import get_queue_adapter
from app.adapters.storage import get_storage_adapter
from app.core.db import get_db
from app.schemas.attachment import AttachmentUploadResponse
from app.services.audit_log_service import add_audit_log
from app.services.email_store import get_email_by_message_id, update_email_by_message_id

router = APIRouter(prefix="/attachments", tags=["attachments"])


@router.post("/{message_id}/upload", response_model=AttachmentUploadResponse)
def upload_attachment(
    message_id: str,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
):
    email = get_email_by_message_id(db, message_id)
    if not email:
        raise HTTPException(status_code=404, detail="Email not found")

    storage = get_storage_adapter()
    queue = get_queue_adapter()

    saved_path = storage.save_file(message_id, file)

    existing_attachments = email.attachment_names
    if isinstance(existing_attachments, str):
        existing_attachments = [existing_attachments]

    updated_attachment_names = list(existing_attachments or [])
    if file.filename and file.filename not in updated_attachment_names:
        updated_attachment_names.append(file.filename)

    update_email_by_message_id(
        db,
        message_id,
        {
            "attachment_names": updated_attachment_names,
            "raw_file_location": saved_path,
            "queue_status": "queued",
        },
    )

    add_audit_log(
        db,
        message_id,
        "attachment_upload",
        "success",
        f"Attachment uploaded: {file.filename}",
    )

    queue_result = queue.enqueue(message_id)

    add_audit_log(
        db,
        message_id,
        "queue_enqueue",
        "success",
        f"Document added to processing queue automatically after upload",
    )

    return AttachmentUploadResponse(
        message_id=message_id,
        filename=file.filename or "uploaded_file",
        raw_file_location=saved_path,
        message="Attachment uploaded and queued successfully",
    )
