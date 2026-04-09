from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.adapters.ai import get_ai_adapter
from app.core.db import get_db
from app.core.telemetry import get_tracer
from app.schemas.email import EmailIntakeRequest, EmailIntakeResponse, EmailRecord
from app.services.audit_log_service import add_audit_log
from app.services.email_store import (
    create_email,
    get_all_emails,
    get_email_by_message_id,
    to_email_record,
)

router = APIRouter(prefix="/emails", tags=["emails"])
tracer = get_tracer("ai-email-intake")


@router.post("/intake", response_model=EmailIntakeResponse)
def intake_email(payload: EmailIntakeRequest, db: Session = Depends(get_db)):
    with tracer.start_as_current_span("email.intake") as span:
        span.set_attribute("message_id", payload.message_id)
        span.set_attribute("sender", payload.sender)
        span.set_attribute("attachment_names_count", len(payload.attachment_names or []))

        existing = get_email_by_message_id(db, payload.message_id)
        if existing:
            span.set_attribute("email.exists", True)
            raise HTTPException(status_code=400, detail="Email with this message_id already exists")

        ai = get_ai_adapter()

        with tracer.start_as_current_span("email.classification") as classification_span:
            classification_span.set_attribute("message_id", payload.message_id)
            document_type, review_required = ai.classify_document(payload.subject)
            classification_span.set_attribute("document_type", document_type)
            classification_span.set_attribute("review_required", review_required)

        with tracer.start_as_current_span("email.db_create") as db_span:
            db_span.set_attribute("message_id", payload.message_id)
            db_span.set_attribute("document_type", document_type)

            create_email(
                db,
                {
                    "sender": payload.sender,
                    "subject": payload.subject,
                    "message_id": payload.message_id,
                    "attachment_names": payload.attachment_names,
                    "processing_status": "received",
                    "queue_status": "not_queued",
                    "document_type": document_type,
                    "review_required": review_required,
                },
            )

        with tracer.start_as_current_span("email.audit_log") as audit_span:
            audit_span.set_attribute("message_id", payload.message_id)
            audit_span.set_attribute("document_type", document_type)

            add_audit_log(
                db,
                payload.message_id,
                "email_intake",
                "success",
                f"Email received and classified as {document_type}",
            )

        return EmailIntakeResponse(
            status="accepted",
            message="Email metadata received successfully",
            message_id=payload.message_id,
        )


@router.get("", response_model=list[EmailRecord])
def list_emails(db: Session = Depends(get_db)):
    emails = get_all_emails(db)
    return [to_email_record(email) for email in emails]


@router.get("/{message_id}", response_model=EmailRecord)
def get_email(message_id: str, db: Session = Depends(get_db)):
    email = get_email_by_message_id(db, message_id)
    if not email:
        raise HTTPException(status_code=404, detail="Email not found")
    return to_email_record(email)
