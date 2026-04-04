from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.db import get_db
from app.schemas.document import DocumentProcessResponse
from app.services.email_store import get_next_queued_email, update_email_by_message_id
from app.services.validation_service import validate_extracted_data
from app.services.audit_log_service import add_audit_log

router = APIRouter(prefix="/workers", tags=["workers"])


@router.post("/process-next", response_model=DocumentProcessResponse)
def process_next_queued_item(db: Session = Depends(get_db)):
    email = get_next_queued_email(db)

    if not email:
        raise HTTPException(status_code=404, detail="No queued items found")

    document_type = email.document_type
    extracted_data = None
    raw_extracted_text = None
    subject = email.subject.lower()

    if document_type == "invoice":
        if "high" in subject:
            extracted_data = {
                "vendor_name": "Demo Vendor",
                "invoice_number": "INV-HIGH-001",
                "total_amount": 25000.0,
                "currency": "EUR",
            }
            raw_extracted_text = "Invoice INV-HIGH-001 from Demo Vendor. Total amount 25000 EUR."
        elif "invalid" in subject:
            extracted_data = {
                "vendor_name": "Demo Vendor",
                "invoice_number": "",
                "total_amount": -50.0,
                "currency": "EUR",
            }
            raw_extracted_text = "Invoice with invalid amount -50 EUR and missing invoice number."
        elif "missing-vendor" in subject:
            extracted_data = {
                "vendor_name": None,
                "invoice_number": "INV-002",
                "total_amount": 500.0,
                "currency": "EUR",
            }
            raw_extracted_text = "Invoice INV-002. Total amount 500 EUR. Vendor missing."
        else:
            extracted_data = {
                "vendor_name": "Demo Vendor",
                "invoice_number": "INV-001",
                "total_amount": 120.5,
                "currency": "EUR",
            }
            raw_extracted_text = "Invoice INV-001 from Demo Vendor. Total amount 120.5 EUR."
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
