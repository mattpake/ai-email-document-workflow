from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.db import get_db
from app.schemas.document import DocumentProcessResponse
from app.services.email_store import get_next_queued_email, update_email_by_message_id
from app.services.validation_service import validate_extracted_data
from app.services.audit_log_service import add_audit_log
from app.adapters.ai import get_ai_adapter

router = APIRouter(prefix="/workers", tags=["workers"])


@router.post("/process-next", response_model=DocumentProcessResponse)
def process_next_queued_item(db: Session = Depends(get_db)):
    email = get_next_queued_email(db)

    if not email:
        raise HTTPException(status_code=404, detail="No queued items found")

    ai = get_ai_adapter()

    extracted_data = None
    raw_extracted_text = None

    if email.document_type == "invoice":
        extracted_data = ai.extract_invoice_fields(email.subject, email.raw_extracted_text)

        if extracted_data:
            invoice_number = extracted_data.get("invoice_number", "UNKNOWN")
            vendor_name = extracted_data.get("vendor_name", "UNKNOWN")
            total_amount = extracted_data.get("total_amount", "UNKNOWN")
            currency = extracted_data.get("currency", "")
            raw_extracted_text = (
                f"Invoice {invoice_number} from {vendor_name}. "
                f"Total amount {total_amount} {currency}."
            )
    else:
        raw_extracted_text = "Non-invoice document or unsupported content."

    validation = validate_extracted_data(extracted_data)

    updated_email = update_email_by_message_id(
        db,
        email.message_id,
        {
            "processing_status": "processed",
            "queue_status": "processed",
            "routing_state": validation["routing_state"],
            "validation_result": validation["validation_result"],
            "extracted_data": extracted_data,
            "raw_extracted_text": raw_extracted_text,
        },
    )

    add_audit_log(
        db,
        email.message_id,
        "worker_processing",
        "success",
        f"Worker processed queued item with routing_state={validation['routing_state']}",
    )

    return DocumentProcessResponse(
        message_id=updated_email.message_id,
        processing_status=updated_email.processing_status,
        document_type=updated_email.document_type,
        extracted_data=extracted_data,
        routing_state=validation["routing_state"],
        validation_result=validation["validation_result"],
    )
