import json
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.db import get_db
from app.schemas.email import EmailIntakeRequest, EmailIntakeResponse, EmailRecord
from app.services.email_store import add_email, get_all_emails, get_email_by_message_id
from app.services.audit_log_service import add_audit_log

router = APIRouter(prefix="/emails", tags=["emails"])


def classify_document(subject: str) -> tuple[str, bool]:
    lowered = subject.lower()

    if "invoice" in lowered:
        return "invoice", False

    return "non_invoice", False


def to_email_record(email) -> EmailRecord:
    return EmailRecord(
        sender=email.sender,
        subject=email.subject,
        message_id=email.message_id,
        attachment_names=json.loads(email.attachment_names),
        processing_status=email.processing_status,
        queue_status=email.queue_status,
        document_type=email.document_type,
        review_required=email.review_required,
        routing_state=email.routing_state,
        validation_result=json.loads(email.validation_result) if email.validation_result else None,
        extracted_data=json.loads(email.extracted_data) if email.extracted_data else None,
        raw_extracted_text=email.raw_extracted_text,
        raw_file_location=email.raw_file_location,
    )


@router.post("/intake", response_model=EmailIntakeResponse)
def intake_email(payload: EmailIntakeRequest, db: Session = Depends(get_db)):
    existing_email = get_email_by_message_id(db, payload.message_id)
    if existing_email:
        raise HTTPException(status_code=400, detail="Email with this message_id already exists")

    document_type, review_required = classify_document(payload.subject)

    first_attachment = payload.attachment_names[0] if payload.attachment_names else "unknown_file"
    raw_file_location = f"local://mock-storage/{payload.message_id}/{first_attachment}"

    email_record = {
        "sender": payload.sender,
        "subject": payload.subject,
        "message_id": payload.message_id,
        "attachment_names": payload.attachment_names,
        "processing_status": "received",
        "queue_status": "not_queued",
        "document_type": document_type,
        "review_required": review_required,
        "routing_state": None,
        "validation_result": None,
        "extracted_data": None,
        "raw_extracted_text": None,
        "raw_file_location": raw_file_location,
    }

    add_email(db, email_record)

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
