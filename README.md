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
