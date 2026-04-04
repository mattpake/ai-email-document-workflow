from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.db import get_db
from app.schemas.audit_log import AuditLogRecord
from app.services.audit_log_service import get_audit_logs_by_message_id

router = APIRouter(prefix="/audit-logs", tags=["audit_logs"])


@router.get("/{message_id}", response_model=list[AuditLogRecord])
def list_audit_logs(message_id: str, db: Session = Depends(get_db)):
    logs = get_audit_logs_by_message_id(db, message_id)
    return [
        AuditLogRecord(
            id=log.id,
            message_id=log.message_id,
            step=log.step,
            status=log.status,
            detail=log.detail,
        )
        for log in logs
    ]
