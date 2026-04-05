from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.db import get_db
from app.schemas.parsing import ParsingResponse
from app.services.email_store import get_email_by_message_id, update_email_by_message_id
from app.services.audit_log_service import add_audit_log
from app.adapters.parser import get_parser_adapter

router = APIRouter(prefix="/parsing", tags=["parsing"])


@router.post("/{message_id}/extract-text", response_model=ParsingResponse)
def extract_text(message_id: str, db: Session = Depends(get_db)):
    email = get_email_by_message_id(db, message_id)

    if not email:
        raise HTTPException(status_code=404, detail="Email not found")

    parser = get_parser_adapter()
    parsed_text = parser.extract_text(email.raw_file_location)

    updated_email = update_email_by_message_id(
        db,
        message_id,
        {
            "raw_extracted_text": parsed_text,
        },
    )

    add_audit_log(
        db,
        message_id,
        "document_parsing",
        "success",
        f"Extracted raw text from file location {email.raw_file_location}",
    )

    return ParsingResponse(
        message_id=updated_email.message_id,
        raw_file_location=updated_email.raw_file_location,
        raw_extracted_text=updated_email.raw_extracted_text or "",
        message="Raw text extracted successfully",
    )
