from fastapi import APIRouter, HTTPException
from app.schemas.document import DocumentProcessResponse
from app.services.email_store import get_email_by_message_id, update_email_by_message_id
from app.services.validation_service import validate_extracted_data

router = APIRouter(prefix="/documents", tags=["documents"])


@router.post("/{message_id}/process", response_model=DocumentProcessResponse)
def process_document(message_id: str):
    email = get_email_by_message_id(message_id)

    if not email:
        raise HTTPException(status_code=404, detail="Email not found")

    document_type = email["document_type"]

    extracted_data = None

    if document_type == "invoice":
        extracted_data = {
            "vendor_name": "Demo Vendor",
            "invoice_number": "INV-001",
            "total_amount": 120.5,
            "currency": "EUR",
        }

    validation = validate_extracted_data(extracted_data)

    updated_email = update_email_by_message_id(
        message_id,
        {
            "processing_status": "processed",
            "extracted_data": extracted_data,
            "routing_state": validation["routing_state"],
            "validation_result": validation["validation_result"],
        },
    )

    return DocumentProcessResponse(
        message_id=updated_email["message_id"],
        processing_status=updated_email["processing_status"],
        document_type=updated_email["document_type"],
        extracted_data=updated_email.get("extracted_data"),
        routing_state=updated_email["routing_state"],
        validation_result=updated_email["validation_result"],
    )
