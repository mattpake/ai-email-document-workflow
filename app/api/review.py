from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.db import get_db
from app.schemas.review import ReviewItem
from app.services.email_store import get_review_items

router = APIRouter(prefix="/review-items", tags=["review"])


@router.get("", response_model=list[ReviewItem])
def list_review_items(db: Session = Depends(get_db)):
    items = get_review_items(db)
    return [
        ReviewItem(
            sender=item.sender,
            subject=item.subject,
            message_id=item.message_id,
            processing_status=item.processing_status,
            document_type=item.document_type,
            routing_state=item.routing_state,
        )
        for item in items
    ]
