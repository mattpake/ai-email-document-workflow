import json

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from sqlalchemy.orm import Session

from app.adapters.queue import get_queue_adapter
from app.adapters.storage import get_storage_adapter
from app.core.db import get_db
from app.core.telemetry import get_tracer
from app.schemas.attachment import AttachmentUploadResponse
from app.services.audit_log_service import add_audit_log
from app.services.email_store import get_email_by_message_id, update_email_by_message_id

router = APIRouter(prefix="/attachments", tags=["attachments"])
tracer = get_tracer("ai-email-attachments")


def _normalize_attachment_names(value):
    if value is None:
        return []
    if isinstance(value, list):
        return value
    if isinstance(value, str):
        try:
            parsed = json.loads(value)
            if isinstance(parsed, list):
                return parsed
        except json.JSONDecodeError:
            pass
        return []
    return []


@router.post("/{message_id}/upload", response_model=AttachmentUploadResponse)
def upload_attachment(
    message_id: str,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
):
    with tracer.start_as_current_span("attachment.upload") as span:
        span.set_attribute("message_id", message_id)
        span.set_attribute("filename", file.filename or "uploaded_file")

        email = get_email_by_message_id(db, message_id)
        if not email:
            raise HTTPException(status_code=404, detail="Email not found")

        storage = get_storage_adapter()
        queue = get_queue_adapter()

        with tracer.start_as_current_span("attachment.storage_save") as storage_span:
            storage_span.set_attribute("message_id", message_id)
            storage_span.set_attribute("filename", file.filename or "uploaded_file")
            saved_path = storage.save_file(message_id, file)
            storage_span.set_attribute("raw_file_location", saved_path)

        updated_attachment_names = _normalize_attachment_names(email.attachment_names)
        if file.filename and file.filename not in updated_attachment_names:
            updated_attachment_names.append(file.filename)

        with tracer.start_as_current_span("attachment.db_update") as db_span:
            db_span.set_attribute("message_id", message_id)
            db_span.set_attribute("attachment_names_count", len(updated_attachment_names))

            update_email_by_message_id(
                db,
                message_id,
                {
                    "attachment_names": updated_attachment_names,
                    "raw_file_location": saved_path,
                    "queue_status": "queued",
                },
            )

        with tracer.start_as_current_span("attachment.audit_log") as audit_span:
            audit_span.set_attribute("message_id", message_id)
            audit_span.set_attribute("filename", file.filename or "uploaded_file")

            add_audit_log(
                db,
                message_id,
                "attachment_upload",
                "success",
                f"Attachment uploaded: {file.filename}",
            )

        with tracer.start_as_current_span("queue.enqueue") as enqueue_span:
            enqueue_span.set_attribute("message_id", message_id)
            queue.enqueue(message_id)

        with tracer.start_as_current_span("queue.audit_log") as queue_audit_span:
            queue_audit_span.set_attribute("message_id", message_id)

            add_audit_log(
                db,
                message_id,
                "queue_enqueue",
                "success",
                "Document added to processing queue automatically after upload",
            )

        return AttachmentUploadResponse(
            message_id=message_id,
            filename=file.filename or "uploaded_file",
            raw_file_location=saved_path,
            message="Attachment uploaded and queued successfully",
        )
