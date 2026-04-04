from fastapi import FastAPI
from app.api.emails import router as emails_router
from app.api.documents import router as documents_router

app = FastAPI(title="AI Email Document Workflow")

app.include_router(emails_router)
app.include_router(documents_router)


@app.get("/")
def read_root():
    return {"message": "AI Email Document Workflow"}


@app.get("/health")
def health():
    return {"status": "ok"}
