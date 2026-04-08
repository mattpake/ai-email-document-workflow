import json

from sqlalchemy.orm import Session

from app.models.email import EmailRecordDB


def _decode_json_field(value, default):
    if value is None:
        return default
    if isinstance(value, str):
        try:
            return json.loads(value)
        except json.JSONDecodeError:
            return default
    return value


def create_email(db: Session, email_data: dict):
    payload = email_data.copy()

    if "attachment_names" in payload and payload["attachment_names"] is not None:
        payload["attachment_names"] = json.dumps(payload["attachment_names"])

    email = EmailRecordDB(**payload)
    db.add(email)
    db.commit()
    db.refresh(email)
    return email


def get_all_emails(db: Session):
    return db.query(EmailRecordDB).all()


def get_email_by_message_id(db: Session, message_id: str):
    return db.query(EmailRecordDB).filter(EmailRecordDB.message_id == message_id).first()


def update_email_by_message_id(db: Session, message_id: str, updates: dict):
    email = db.query(EmailRecordDB).filter(EmailRecordDB.message_id == message_id).first()
    if not email:
        return None

    for key, value in updates.items():
        if key in ("attachment_names", "validation_result", "extracted_data") and value is not None:
            setattr(email, key, json.dumps(value))
        else:
            setattr(email, key, value)

    db.commit()
    db.refresh(email)
    return email


def get_review_items(db: Session):
    return db.query(EmailRecordDB).filter(EmailRecordDB.routing_state == "needs_review").all()


def to_email_record(email: EmailRecordDB):
    return {
        "sender": email.sender,
        "subject": email.subject,
        "message_id": email.message_id,
        "attachment_names": _decode_json_field(email.attachment_names, []),
        "processing_status": email.processing_status,
        "queue_status": email.queue_status,
        "document_type": email.document_type,
        "review_required": email.review_required,
        "routing_state": email.routing_state,
        "validation_result": _decode_json_field(email.validation_result, None),
        "extracted_data": _decode_json_field(email.extracted_data, None),
        "raw_extracted_text": email.raw_extracted_text,
        "raw_file_location": email.raw_file_location,
        "retry_count": email.retry_count,
        "last_error": email.last_error,
    }
