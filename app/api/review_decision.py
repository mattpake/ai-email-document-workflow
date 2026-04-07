import json

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.db import get_db
from app.schemas.review_decision import ReviewDecisionRequest, ReviewDecisionResponse
from app.services.audit_log_service import add_audit_log
from app.services.email_store import get_email_by_message_id, update_email_by_message_id
from app.services.validation_service import validate_extracted_data

router = APIRouter(prefix="/review", tags=["review"])


def _maybe_json_load(value):
    if isinstance(value, str):
        try:
            return json.loads(value)
        except json.JSONDecodeError:
            return value
    return value


@router.post("/{message_id}/decision", response_model=ReviewDecisionResponse)
def review_decision(
    message_id: str,
    payload: ReviewDecisionRequest,
    db: Session = Depends(get_db),
):
    email = get_email_by_message_id(db, message_id)
    if not email:
        raise HTTPException(status_code=404, detail="Email not found")

    decision = payload.decision
    note = payload.note

    if decision == "approve":
        updated_email = update_email_by_message_id(
            db,
            message_id,
            {
                "routing_state": "valid",
                "processing_status": "reviewed",
                "review_required": False,
            },
        )

    elif decision == "reject":
        updated_email = update_email_by_message_id(
            db,
            message_id,
            {
                "routing_state": "invalid",
                "processing_status": "reviewed",
                "review_required": False,
            },
        )

    elif decision == "correct":
        if not payload.corrected_data:
            raise HTTPException(
                status_code=400,
                detail="corrected_data is required when decision='correct'",
            )

        validation = validate_extracted_data(payload.corrected_data)

        updated_email = update_email_by_message_id(
            db,
            message_id,
            {
                "extracted_data": payload.corrected_data,
                "routing_state": validation["routing_state"],
                "validation_result": validation["validation_result"],
                "processing_status": "reviewed",
                "review_required": False,
            },
        )
    else:
        raise HTTPException(status_code=400, detail="Invalid decision")

    add_audit_log(
        db,
        message_id,
        "review_decision",
        "success",
        f"Manual review decision={decision}" + (f" note={note}" if note else ""),
    )

    return ReviewDecisionResponse(
        message_id=updated_email.message_id,
        decision=decision,
        routing_state=updated_email.routing_state,
        processing_status=updated_email.processing_status,
        extracted_data=_maybe_json_load(updated_email.extracted_data),
        note=note,
    )
