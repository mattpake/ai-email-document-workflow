from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from sqlalchemy.orm import Session

from app.core.db import get_db
from app.schemas.attachments import AttachmentUploadResponse
from app.services.email_store import get_email_by_message_id, update_email_by_message_id
from app.services.audit_log_service import add_audit_log
from app.adapters.storage import get_storage_adapter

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
    saved_path = storage.save_file(message_id, file)

    current_attachments = []
    if email.attachment_names:
        import json
        current_attachments = json.loads(email.attachment_names)

    if file.filename and file.filename not in current_attachments:
        current_attachments.append(file.filename)

    update_email_by_message_id(
        db,
        message_id,
        {
            "attachment_names": current_attachments,
            "raw_file_location": saved_path,
        },
    )

    add_audit_log(
        db,
        message_id,
        "attachment_upload",
        "success",
        f"Attachment uploaded: {file.filename}",
    )

    return AttachmentUploadResponse(
        message_id=message_id,
        filename=file.filename or "uploaded_file",
        raw_file_location=saved_path,
        message="Attachment uploaded successfully",
    )
