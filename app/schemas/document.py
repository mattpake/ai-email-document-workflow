from pydantic import BaseModel
from typing import Optional, Literal


class ExtractedInvoiceData(BaseModel):
    vendor_name: Optional[str] = None
    invoice_number: Optional[str] = None
    invoice_date: Optional[str] = None
    customer_name: Optional[str] = None
    subtotal: Optional[float] = None
    tax_amount: Optional[float] = None
    total_amount: Optional[float] = None
    currency: Optional[str] = None
    confidence_score: Optional[float] = None
    review_recommendation: Optional[Literal["auto_approve", "review", "reject"]] = None
    review_reason: Optional[str] = None


class ValidationResult(BaseModel):
    is_valid: bool
    missing_fields: list[str]


class DocumentProcessResponse(BaseModel):
    message_id: str
    processing_status: str
    document_type: str
    extracted_data: Optional[ExtractedInvoiceData] = None
    routing_state: str
    validation_result: ValidationResult
