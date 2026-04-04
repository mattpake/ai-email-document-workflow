import json
from sqlalchemy.orm import Session
from app.models.email import EmailRecordDB


def add_email(db: Session, email_data: dict):
    db_email = EmailRecordDB(
        sender=email_data["sender"],
        subject=email_data["subject"],
        message_id=email_data["message_id"],
        attachment_names=json.dumps(email_data["attachment_names"]),
        processing_status=email_data["processing_status"],
        queue_status=email_data.get("queue_status"),
        document_type=email_data.get("document_type"),
        review_required=email_data["review_required"],
        routing_state=email_data.get("routing_state"),
        validation_result=json.dumps(email_data["validation_result"]) if email_data.get("validation_result") is not None else None,
        extracted_data=json.dumps(email_data["extracted_data"]) if email_data.get("extracted_data") is not None else None,
        raw_extracted_text=email_data.get("raw_extracted_text"),
        raw_file_location=email_data.get("raw_file_location"),
    )
    db.add(db_email)
    db.commit()
    db.refresh(db_email)
    return db_email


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


def get_next_queued_email(db: Session):
    return (
        db.query(EmailRecordDB)
        .filter(EmailRecordDB.queue_status == "queued")
        .order_by(EmailRecordDB.id.asc())
        .first()
    )
