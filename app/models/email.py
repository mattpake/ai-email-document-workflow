from sqlalchemy import Boolean, Column, Integer, String, Text
from app.core.db import Base


class EmailRecordDB(Base):
    __tablename__ = "emails"

    id = Column(Integer, primary_key=True, index=True)
    sender = Column(String, nullable=False)
    subject = Column(String, nullable=False)
    message_id = Column(String, unique=True, index=True, nullable=False)
    attachment_names = Column(Text, nullable=False)
    processing_status = Column(String, nullable=False)
    queue_status = Column(String, nullable=True)
    document_type = Column(String, nullable=True)
    review_required = Column(Boolean, nullable=False, default=False)
    routing_state = Column(String, nullable=True)
    validation_result = Column(Text, nullable=True)
    extracted_data = Column(Text, nullable=True)
    raw_extracted_text = Column(Text, nullable=True)
    raw_file_location = Column(String, nullable=True)
