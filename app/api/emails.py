from fastapi import APIRouter, HTTPException
from app.schemas.email import EmailIntakeRequest, EmailIntakeResponse, EmailRecord
from app.services.email_store import add_email, get_all_emails, get_email_by_message_id

router = APIRouter(prefix="/emails", tags=["emails"])


def classify_document(subject: str) -> tuple[str, bool]:
    lowered = subject.lower()

    if "invoice" in lowered:
        return "invoice", False

    return "non_invoice", False


@router.post("/intake", response_model=EmailIntakeResponse)
def intake_email(payload: EmailIntakeRequest):
    document_type, review_required = classify_document(payload.subject)

    email_record = {
        "sender": payload.sender,
        "subject": payload.subject,
        "message_id": payload.message_id,
        "attachment_names": payload.attachment_names,
        "processing_status": "received",
        "document_type": document_type,
        "review_required": review_required,
    }

    add_email(email_record)

    return EmailIntakeResponse(
        status="accepted",
        message="Email metadata received successfully",
        message_id=payload.message_id,
    )


@router.get("", response_model=list[EmailRecord])
def list_emails():
    return get_all_emails()


@router.get("/{message_id}", response_model=EmailRecord)
def get_email(message_id: str):
    email = get_email_by_message_id(message_id)
    if not email:
        raise HTTPException(status_code=404, detail="Email not found")
    return email
