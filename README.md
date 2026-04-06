# AI Email Document Workflow

Small but realistic backend MVP for processing incoming business emails and attached documents, with a focus on invoice-like workflows.

## What this project does

This project simulates an end-to-end document processing pipeline:

1. receives email metadata
2. classifies whether the email/document looks like an invoice
3. processes the document
4. extracts mock structured invoice data
5. validates the extracted result
6. decides a routing state
7. stores data in PostgreSQL
8. exposes review items for manual inspection
9. writes audit logs for traceability

The current version is an MVP with mock extraction and validation logic, but the structure is ready for later integration with:
- Azure OpenAI
- GPT Agent SDK
- Azure AI Document Intelligence
- Azure Service Bus
- Azure Blob Storage

## Current features

- FastAPI backend
- PostgreSQL persistence
- Docker-based local database
- Email intake API
- Basic document classification:
  - `invoice`
  - `non_invoice`
- Mock document processing
- Mock invoice field extraction
- Validation result generation
- Routing state generation
- Review queue endpoint
- Audit log endpoint

## Current tech stack

- Python
- FastAPI
- Uvicorn
- PostgreSQL
- SQLAlchemy
- Docker / Docker Compose

## API endpoints

### Health and root
- `GET /`
- `GET /health`

### Email intake
- `POST /emails/intake`
- `GET /emails`
- `GET /emails/{message_id}`

### Document processing
- `POST /documents/{message_id}/process`

### Review flow
- `GET /review-items`

### Audit logs
- `GET /audit-logs/{message_id}`

## Example workflow

### 1. Receive email

Send email metadata to:

`POST /emails/intake`

Example payload:

```json
{
  "sender": "supplier@example.com",
  "subject": "Invoice June 2026",
  "message_id": "msg-db-002",
  "attachment_names": ["invoice_june_2026.pdf"]
}
2. Process document

Call:

POST /documents/msg-db-002/process

This simulates:

document processing
extraction
validation
routing decision
3. Inspect stored email

Call:

GET /emails/msg-db-002

4. Review flagged items

Call:

GET /review-items

5. Inspect audit trail

Call:

GET /audit-logs/msg-db-002

Routing behavior

The current MVP uses simple logic:

if extracted invoice data is complete -> valid
if extracted data is missing -> needs_review

Example review case:

non-invoice subject
no extracted data
routing state becomes needs_review
Local setup
1. Create Python virtual environment
python3 -m venv .venv
source .venv/bin/activate
2. Install dependencies
python -m pip install -r requirements.txt
3. Start PostgreSQL with Docker
docker compose up -d
docker compose ps
4. Run the FastAPI app
uvicorn app.main:app --reload
5. Open Swagger UI

Open in browser:

http://127.0.0.1:8000/docs

Database

The project currently uses a PostgreSQL container defined in docker-compose.yml.

Current database tables:

emails
audit_logs

The emails table stores:

email metadata
processing status
document type
review requirement
routing state
validation result
extracted data

The audit_logs table stores:

message id
workflow step
step status
detail text
Example SQL checks

Inspect emails:

docker exec -it ai_email_postgres psql -U app_user -d ai_email_workflow -c "SELECT message_id, processing_status, document_type, routing_state FROM emails;"

Inspect audit logs:

docker exec -it ai_email_postgres psql -U app_user -d ai_email_workflow -c "SELECT id, message_id, step, status, detail FROM audit_logs ORDER BY id;"

If output opens in pager mode and you see (END), press:

q

Project structure
app/
  api/
    audit_logs.py
    documents.py
    emails.py
    review.py
  core/
    db.py
  models/
    audit_log.py
    email.py
  schemas/
    audit_log.py
    document.py
    email.py
    review.py
  services/
    audit_log_service.py
    email_store.py
    validation_service.py
  main.py
Current limitations

This is still an MVP. Right now it uses:

mock document extraction
simple rule-based classification
simple validation logic
no real OCR
no real mailbox integration
no blob storage
no async queue yet
Next planned improvements
real OCR / document parsing
Azure AI Document Intelligence integration
Azure OpenAI / GPT extraction
async processing via queue
blob storage for raw files
duplicate detection
suspicious invoice heuristics
review actions
deployment on Azure
Goal of the project

The goal is to show a realistic enterprise-style AI workflow:

deterministic backend orchestration
controlled use of AI logic
validation and routing
manual review support
persistence and auditability