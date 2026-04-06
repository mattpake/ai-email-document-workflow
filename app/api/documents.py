import json

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.adapters.ai import get_ai_adapter
from app.core.db import get_db
from app.schemas.document import DocumentProcessResponse
from app.services.audit_log_service import add_audit_log
from app.services.email_store import get_email_by_message_id, update_email_by_message_id
from app.services.validation_service import validate_extracted_data

router = APIRouter(prefix="/documents", tags=["documents"])


def _maybe_json_load(value):
    if isinstance(value, str):
        try:
            return json.loads(value)
        except json.JSONDecodeError:
            return value
    return value


@router.post("/{message_id}/process", response_model=DocumentProcessResponse)
def process_document(message_id: str, db: Session = Depends(get_db)):
    email = get_email_by_message_id(db, message_id)

    if not email:
        raise HTTPException(status_code=404, detail="Email not found")

    ai = get_ai_adapter()

    document_type = email.document_type
    extracted_data = None
    raw_extracted_text = email.raw_extracted_text

    if document_type == "invoice":
        extracted_data = ai.extract_invoice_fields(
            subject=email.subject,
            raw_text=raw_extracted_text,
        )
    else:
        raw_extracted_text = raw_extracted_text or "Non-invoice document or unsupported content."

    validation = validate_extracted_data(extracted_data)

    updated_email = update_email_by_message_id(
        db,
        message_id,
        {
            "processing_status": "processed",
            "routing_state": validation["routing_state"],
            "validation_result": validation["validation_result"],
            "extracted_data": extracted_data,
            "raw_extracted_text": raw_extracted_text,
        },
    )

    add_audit_log(
        db,
        message_id,
        "document_processing",
        "success",
        f"Processed document with routing_state={validation['routing_state']}",
    )

    return DocumentProcessResponse(
        message_id=updated_email.message_id,
        processing_status=updated_email.processing_status,
        document_type=updated_email.document_type,
        extracted_data=_maybe_json_load(updated_email.extracted_data),
        routing_state=updated_email.routing_state,
        validation_result=_maybe_json_load(updated_email.validation_result),
    )
