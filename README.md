# AI Email Document Workflow

Backend MVP for processing incoming business emails and attached documents, with a focus on invoice workflows powered by Azure services and AI extraction.

## What this project does

This project implements an end-to-end document workflow that can:

- receive email metadata
- upload and store document attachments
- classify incoming documents
- queue documents for processing
- extract text from uploaded files
- extract structured invoice fields using AI
- validate extracted data against business rules
- route documents based on validation results
- store results in PostgreSQL
- keep audit logs for every processing step
- expose telemetry through Azure Application Insights

The current implementation is built around a FastAPI application, which acts as the main test and orchestration layer. Workflow steps are triggered through API endpoints and can be tested through Swagger UI or curl.

## Current architecture

The system is currently designed around two connected layers:

### 1. FastAPI request layer

Handles incoming HTTP requests such as:

- email intake
- attachment upload
- queue enqueue
- worker processing endpoints
- review actions
- audit log reads

### 2. Business workflow layer

Runs document workflow steps inside the FastAPI flow, including:

- email intake
- attachment upload
- blob storage save
- queue enqueue
- worker processing
- blob download
- OCR / text extraction
- AI extraction
- validation
- DB update
- audit log write
- retry / dead-letter handling

This means the project is not only "an API" and not only "a worker" either. Right now, FastAPI is the main orchestrator used to test and execute the processing flow.

## Main features

### Business features
- Email intake API
- Attachment upload API
- Invoice / non-invoice classification
- OCR / raw text extraction
- AI-based invoice field extraction
- Validation and routing
- Review queue for flagged items
- Audit log trail per message
- Retry and dead-letter handling for failed worker processing

### Technical features
- FastAPI backend
- PostgreSQL persistence
- Azure Blob Storage integration
- Azure Service Bus integration
- Azure OpenAI integration
- Azure Document Intelligence integration
- Application Insights + OpenTelemetry telemetry
- Dockerized deployment
- Azure Container Apps deployment
- Adapter-based architecture for external integrations

## Tech stack

- **Language**: Python 3.11
- **API**: FastAPI
- **Server**: Uvicorn
- **Database**: PostgreSQL
- **ORM**: SQLAlchemy 2.0
- **Storage**: Azure Blob Storage
- **Queue**: Azure Service Bus
- **AI extraction**: Azure OpenAI
- **OCR / parsing**: Azure Document Intelligence
- **Monitoring**: Azure Application Insights, OpenTelemetry
- **Containerization**: Docker
- **Cloud runtime**: Azure Container Apps

## Project structure

```
app/
├── adapters/
│   ├── ai/
│   ├── parser/
│   ├── queue/
│   └── storage/
├── api/
│   ├── attachments.py
│   ├── audit_logs.py
│   ├── documents.py
│   ├── emails.py
│   ├── parsing.py
│   ├── queue.py
│   ├── review.py
│   ├── review_decision.py
│   └── workers.py
├── core/
│   ├── db.py
│   ├── logging_config.py
│   ├── settings.py
│   └── telemetry.py
├── models/
├── schemas/
└── services/

docs/
scripts/
storage/
Dockerfile
docker-compose.yml
requirements.txt
README.md
```

## API endpoints

### System
- `GET /` — root endpoint
- `GET /health` — health check

### Emails
- `POST /emails/intake` — create email metadata entry
- `GET /emails` — list all emails
- `GET /emails/{message_id}` — get one email by message ID

### Attachments
- `POST /attachments/{message_id}/upload` — upload an attachment for an email

### Queue
- `POST /queue/{message_id}/enqueue` — enqueue a message for processing

### Workers
- `POST /workers/process-next` — process the next queued item
- `POST /workers/process-all` — process all queued items

### Parsing
- `POST /parsing/{message_id}/extract-text` — extract raw text

### Documents
- `POST /documents/{message_id}/process` — process a document directly

### Review
- `GET /review-items` — list items that need manual review
- `POST /review/{message_id}/decision` — submit review decision

### Audit logs
- `GET /audit-logs/{message_id}` — list audit logs for a message

## End-to-end workflow

Typical happy path:

1. Client sends email metadata to `/emails/intake`
2. Client uploads file to `/attachments/{message_id}/upload`
3. Attachment is saved to Azure Blob Storage
4. Message is queued in Azure Service Bus
5. Worker endpoint processes queued message
6. Document text is extracted
7. Azure OpenAI extracts structured invoice fields
8. Validation rules decide routing state
9. Result is stored in PostgreSQL
10. Audit logs are written for the full flow

## Example workflow with curl

### 1. Intake email
```bash
curl -X POST "http://127.0.0.1:8000/emails/intake" \
  -H "accept: application/json" \
  -H "Content-Type: application/json" \
  -d '{
    "sender": "supplier@example.com",
    "subject": "Invoice attachment",
    "message_id": "msg-001",
    "attachment_names": []
  }'
```

### 2. Upload attachment
```bash
curl -X POST "http://127.0.0.1:8000/attachments/msg-001/upload" \
  -H "accept: application/json" \
  -F 'file=@invoice.jpg;type=image/jpeg'
```

### 3. Process next queued document
```bash
curl -X POST "http://127.0.0.1:8000/workers/process-next" \
  -H "accept: application/json" \
  -d ''
```

### 4. Check final state
```bash
curl "http://127.0.0.1:8000/emails/msg-001"
```

### 5. Read audit log
```bash
curl "http://127.0.0.1:8000/audit-logs/msg-001"
```

## Local development

### Prerequisites
- Python 3.11+
- Docker / Docker Compose
- PostgreSQL
- Azure subscription for cloud integrations

### Setup
```bash
git clone <your-repo-url>
cd ai-email-document-workflow

python3 -m venv .venv
source .venv/bin/activate

pip install -r requirements.txt
```

### Run local database
```bash
docker compose up -d
```

### Run application
```bash
uvicorn app.main:app --reload
```

### Open docs
- Swagger UI: http://127.0.0.1:8000/docs
- Health: http://127.0.0.1:8000/health

## Configuration

The application uses environment variables through the settings layer.

Example `.env`:

```env
DATABASE_URL=postgresql+psycopg2://app_user:app_password@localhost:5432/ai_email_workflow

AZURE_STORAGE_ACCOUNT_URL=https://yourstorageaccount.blob.core.windows.net
AZURE_STORAGE_CONTAINER_NAME=uploads

AZURE_SERVICE_BUS_FULLY_QUALIFIED_NAMESPACE=yournamespace.servicebus.windows.net
AZURE_SERVICE_BUS_QUEUE_NAME=document-processing

AZURE_DOCUMENT_INTELLIGENCE_ENDPOINT=https://your-docintel-resource.cognitiveservices.azure.com/
AZURE_DOCUMENT_INTELLIGENCE_KEY=your-docintel-key

AZURE_OPENAI_BASE_URL=https://your-openai-resource.openai.azure.com/openai/v1/
AZURE_OPENAI_MODEL_DEPLOYMENT=gpt-4o-mini
AZURE_OPENAI_API_KEY=your-openai-key

KEY_VAULT_NAME=your-keyvault-name

APPLICATIONINSIGHTS_CONNECTION_STRING=your-app-insights-connection-string
```

**Note:**

- in local development, some secrets may be resolved through Azure CLI / DefaultAzureCredential
- in Azure Container Apps, managed identity and RBAC are used for cloud resource access

## Observability

The project includes telemetry for both layers:

### FastAPI request telemetry
- incoming HTTP requests
- route-level request tracking
- dependency calls
- exceptions

### Business workflow telemetry

Custom spans are emitted for internal processing steps such as:

- email.intake
- attachment.upload
- queue.enqueue
- worker.process_message
- worker.blob_download
- worker.ocr
- worker.ai_extraction
- worker.validation
- worker.db_update
- worker.audit_log

These spans can be inspected in Azure Application Insights and Log Analytics / Workbooks.

## Deployment

### Docker
```bash
docker build -t ai-email-workflow .
docker run -p 8000:8000 --env-file .env ai-email-workflow
```

### Azure

The project has been tested with:

- Azure Container Apps
- Azure Database for PostgreSQL Flexible Server
- Azure Blob Storage
- Azure Service Bus
- Azure Key Vault
- Azure OpenAI
- Azure Document Intelligence
- Azure Application Insights

## Database notes

The current project uses PostgreSQL for:

- email records
- extracted data
- validation results
- routing state
- audit logs

Main tables currently include:

- emails
- audit_logs

If deploying to a fresh environment, database tables must exist before processing requests successfully.

## Current status

### Implemented and tested:
- local FastAPI workflow
- Azure Container Apps deployment
- Azure PostgreSQL connection
- Azure Blob upload
- Azure Service Bus queue processing
- Azure OpenAI extraction
- Azure Document Intelligence parsing
- Application Insights telemetry
- happy-path processing
- retry / dead-letter failure path

### Known limitations
- DB table creation is currently manual / startup-dependent
- worker processing is currently triggered by API endpoints, not by a separate always-on worker service
- retry / DLQ logic exists, but operations flow can still be improved
- configuration and secret handling can be hardened further for production use

### Next improvements
- automatic DB schema initialization or migrations
- cleaner startup lifecycle for production deployments
- stronger error handling around invalid / incomplete messages
- background worker separation from API runtime
- CI/CD pipeline
- production-ready secret references
- role-based deployment documentation

## Why this project exists

This project is an MVP for testing and validating an AI-assisted document workflow on Azure. It is intentionally structured so that integrations can be swapped and the architecture can evolve from an API-driven workflow into a more distributed processing model later.
