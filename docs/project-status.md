# Project Status and Roadmap

## Project
AI Email Document Workflow

## Current status

The project currently provides a working backend MVP for an enterprise-style email-to-document processing workflow.

It already demonstrates:
- API-first backend design
- deterministic orchestration
- structured processing flow
- persistence
- review handling
- auditability
- Azure-ready adapter architecture

---

## Completed

### Core backend
- FastAPI backend running locally
- Swagger/OpenAPI documentation
- modular API structure

### Persistence
- PostgreSQL integration
- email records stored in DB
- processing results stored in DB
- audit logs stored in DB

### Email intake
- email metadata intake endpoint
- message ID support
- sender / subject / attachment names support

### Processing flow
- document classification
- structured extraction mock
- validation logic
- routing logic

### Routing states
- valid
- needs_review
- invalid
- suspicious

### Review and audit
- review items endpoint
- audit logs endpoint
- workflow traceability in database

### File handling
- attachment upload endpoint
- local file storage skeleton
- raw file location storage
- raw extracted text storage

### Parsing / OCR skeleton
- parsing endpoint
- raw text extraction flow
- OCR placeholder logic
- parsing audit logging

### Queue / worker skeleton
- enqueue endpoint
- worker processing endpoint
- queue status tracking
- queue-based workflow skeleton

### Architecture and design
- adapter layers for storage, parser, AI, and queue
- Azure adapter skeleton classes
- architecture diagram in Miro
- Azure migration plan document
- README documentation
- GitHub repository

---

## In progress / partial

These areas are partially represented in the project, but still use local or mock implementations:

### AI layer
Current state:
- mock AI classification
- mock field extraction

Still needed:
- Azure OpenAI integration
- GPT Agent SDK integration
- confidence scoring
- review recommendation

### Parsing / OCR
Current state:
- local parser
- OCR placeholder

Still needed:
- Azure AI Document Intelligence integration
- real OCR extraction from PDF/images

### Queue
Current state:
- local queue adapter
- worker skeleton

Still needed:
- Azure Service Bus integration
- real async worker execution
- retry handling
- dead-letter/failure handling

### Storage
Current state:
- local storage upload
- mock/local file paths

Still needed:
- Azure Blob Storage integration
- blob URL/path persistence

---

## Missing major features

### Mailbox integration
- connect to real mailbox
- read incoming emails
- download attachments automatically
- capture real timestamp from inbox

### Production cloud deployment
- deploy API to Azure Container Apps
- deploy worker to Azure Container Apps
- connect all Azure services

### Monitoring / observability
- Azure Application Insights
- Azure Log Analytics
- structured operational monitoring

### Security
- Azure Key Vault integration
- managed secret handling in Azure
- production-grade configuration management

### Human review UI
- lightweight React review UI or admin screen
- approve / reject / correct workflow

---

## MVP assessment

### What is already covered well
The current project already covers a strong MVP skeleton for:
- intake
- classification
- extraction flow
- validation
- routing
- persistence
- review flow
- audit trail

### What is still needed for a fuller MVP
- real attachment parsing
- real OCR
- real AI extraction
- mailbox ingestion
- blob storage

---

## Interview-ready assessment

### Already strong for interview/demo
- realistic backend design
- deterministic workflow
- review handling
- auditability
- queue / worker concept
- adapter-based architecture
- Azure migration strategy

### Still needed for stronger production story
- real cloud service integrations
- deployment
- monitoring
- retry/failure patterns
- security hardening

---

## Recommended next steps

### Short-term next steps
1. add real Azure Blob Storage adapter
2. add Azure Service Bus adapter
3. add Azure Document Intelligence parser
4. add Azure OpenAI / GPT Agent SDK adapter

### Medium-term next steps
5. deploy API and worker to Azure Container Apps
6. move secrets to Azure Key Vault
7. add monitoring via Application Insights
8. add retry / failure handling

### Nice-to-have next steps
9. add duplicate detection
10. add suspicious invoice heuristics
11. add downstream export API
12. add review UI

---

## Architecture principle

The project should remain:

- backend-driven
- deterministic in orchestration
- AI-assisted only where model reasoning adds value
- auditable
- extensible
- cloud-ready

---

## Summary

This project already demonstrates a strong enterprise-style workflow skeleton.

It is no longer just a demo API:
- it has persistence
- review handling
- audit logs
- queue/worker flow
- file handling
- parsing flow
- Azure migration preparation

The next phase is to replace local/mock adapters with real Azure integrations step by step.
