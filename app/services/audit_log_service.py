from sqlalchemy.orm import Session
from app.models.audit_log import AuditLogDB


def add_audit_log(db: Session, message_id: str, step: str, status: str, detail: str | None = None):
    log = AuditLogDB(
        message_id=message_id,
        step=step,
        status=status,
        detail=detail,
    )
    db.add(log)
    db.commit()
    db.refresh(log)
    return log


def get_audit_logs_by_message_id(db: Session, message_id: str):
    return db.query(AuditLogDB).filter(AuditLogDB.message_id == message_id).all()
