from fastapi import FastAPI

from app.api.attachments import router as attachments_router
from app.api.audit_logs import router as audit_logs_router
from app.api.documents import router as documents_router
from app.api.emails import router as emails_router
from app.api.parsing import router as parsing_router
from app.api.queue import router as queue_router
from app.api.review import router as review_router
from app.api.review_decision import router as review_decision_router
from app.api.workers import router as workers_router
from app.core.logging_config import configure_logging
from app.core.telemetry import configure_telemetry_for_app

configure_logging()

app = FastAPI(title="AI Email Document Workflow")

configure_telemetry_for_app(app, service_name="ai-email-api")

app.include_router(emails_router)
app.include_router(documents_router)
app.include_router(review_router)
app.include_router(review_decision_router)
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
