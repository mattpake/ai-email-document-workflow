from fastapi import FastAPI
from app.api.emails import router as emails_router
from app.api.documents import router as documents_router
from app.api.review import router as review_router
from app.api.audit_logs import router as audit_logs_router
from app.api.queue import router as queue_router
from app.api.workers import router as workers_router
from app.api.attachments import router as attachments_router
from app.api.parsing import router as parsing_router
from app.core.db import Base, engine
from app.models.email import EmailRecordDB
from app.models.audit_log import AuditLogDB

Base.metadata.create_all(bind=engine)

app = FastAPI(title="AI Email Document Workflow")

app.include_router(emails_router)
app.include_router(documents_router)
app.include_router(review_router)
app.include_router(audit_logs_router)
app.include_router(queue_router)
app.include_router(workers_router)
app.include_router(attachments_router)
app.include_router(parsing_router)


@app.get("/")
def read_root():
    return {"message": "AI Email Document Workflow"}


@app.get("/health")
def health():
    return {"status": "ok"}
