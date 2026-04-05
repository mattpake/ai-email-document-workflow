# Azure Migration Plan

This document describes how the current local MVP maps to the future Azure-based production architecture.

## Goal

The goal is to evolve the current local FastAPI + PostgreSQL MVP into a cloud-ready enterprise workflow on Azure for processing incoming emails and attached business documents, mainly invoices.

---

## Current local MVP

The current project already includes:

- FastAPI backend
- PostgreSQL database
- local file upload storage
- queue / worker skeleton
- parsing / OCR placeholder
- AI mock classification and extraction
- review flow
- audit logs
- adapter layers for future infrastructure replacement

---

## Azure target architecture

### API layer
Use **Azure Container Apps** for the main FastAPI API service.

This service will handle:
- email intake
- attachment upload
- review endpoints
- audit log endpoints
- queue submission

### Worker layer
Use a separate **Azure Container App** for background worker processing.

This worker will:
- read messages from Azure Service Bus
- fetch documents from Blob Storage
- call Azure AI Document Intelligence
- call Azure OpenAI / GPT Agent SDK
- validate output
- decide routing state
- persist results into PostgreSQL
- write audit logs

### Database
Replace local PostgreSQL with **Azure Database for PostgreSQL**.

This database will store:
- email metadata
- processing status
- queue status
- extracted structured data
- validation result
- routing state
- raw extracted text
- raw file location
- audit logs

### File storage
Replace local file storage with **Azure Blob Storage**.

Blob Storage will store:
- raw uploaded attachments
- document source files
- future processed/raw outputs if needed

### Queue
Replace local queue skeleton with **Azure Service Bus Queue**.

The queue will be used to:
- enqueue processing requests
- decouple intake from processing
- support future retry handling
- support scaling workers independently

### OCR / document extraction
Replace local parsing placeholder with **Azure AI Document Intelligence**.

Document Intelligence will be used for:
- OCR
- document text extraction
- table extraction
- key/value extraction
- layout-aware parsing

### AI layer
Replace the mock AI adapter with **Azure OpenAI** and later **GPT Agent SDK**.

This AI layer will be used for:
- document classification
- invoice field extraction
- normalization
- routing recommendation
- review recommendation

### Secrets and config
Replace local `.env` secrets with **Azure Key Vault**.

Key Vault should store:
- database connection string
- Blob Storage credentials
- Service Bus credentials
- Azure OpenAI configuration
- Document Intelligence credentials

### Monitoring
Use:
- **Azure Application Insights**
- **Azure Log Analytics**

These services will cover:
- application logs
- worker logs
- failures
- tracing
- monitoring
- observability

---

## Mapping from local components to Azure components

| Local MVP component | Azure target |
|---|---|
| FastAPI local app | Azure Container Apps |
| Worker API skeleton | Worker Container App |
| PostgreSQL in Docker | Azure Database for PostgreSQL |
| `storage/uploads/` | Azure Blob Storage |
| local queue adapter | Azure Service Bus |
| local parser adapter | Azure AI Document Intelligence |
| mock AI adapter | Azure OpenAI / GPT Agent SDK |
| `.env` config | Azure Key Vault |
| local logs + DB audit logs | Application Insights + Log Analytics + DB audit trail |

---

## Current adapter strategy

The project already uses adapter layers so that local implementations can later be replaced with Azure implementations.

### Existing local / mock adapters
- `LocalStorageAdapter`
- `LocalParserAdapter`
- `MockAIAdapter`
- `LocalQueueAdapter`

### Existing Azure skeleton adapters
- `AzureBlobStorageAdapter`
- `AzureDocumentIntelligenceParser`
- `AzureOpenAIAgentAdapter`
- `AzureServiceBusQueueAdapter`

This allows the application to keep the same business flow while changing infrastructure implementations.

---

## Recommended migration order

### Phase 1 - Storage
Replace local file save logic with Azure Blob Storage.

Tasks:
- implement `AzureBlobStorageAdapter`
- upload files to Blob Storage
- store blob path in `raw_file_location`

### Phase 2 - Queue
Replace local queue logic with Azure Service Bus.

Tasks:
- implement `AzureServiceBusQueueAdapter`
- enqueue processing messages into Service Bus
- build worker consumer around Service Bus

### Phase 3 - OCR / parsing
Replace parsing placeholder with Azure AI Document Intelligence.

Tasks:
- implement `AzureDocumentIntelligenceParser`
- extract OCR text from documents
- save real `raw_extracted_text`

### Phase 4 - AI classification and extraction
Replace mock AI with Azure OpenAI / GPT Agent SDK.

Tasks:
- implement `AzureOpenAIAgentAdapter`
- classify document type
- extract structured invoice fields
- normalize output
- add review recommendation

### Phase 5 - Deployment
Deploy API and worker to Azure Container Apps.

Tasks:
- create Dockerfiles if needed
- create deploy configuration
- configure secrets and env vars
- connect services together

### Phase 6 - Monitoring and operations
Add monitoring and operational features.

Tasks:
- integrate Application Insights
- add structured logging
- add correlation IDs
- support retry and failure handling

---

## Suggested Azure services

Minimum recommended Azure resources:

- Azure Container App for API
- Azure Container App for worker
- Azure Database for PostgreSQL
- Azure Blob Storage account
- Azure Service Bus namespace + queue
- Azure OpenAI resource
- Azure AI Document Intelligence resource
- Azure Key Vault
- Azure Application Insights
- Azure Log Analytics workspace

---

## Future production flow

1. Email arrives in mailbox
2. Intake service reads email and metadata
3. Attachment is uploaded to Azure Blob Storage
4. Email metadata is stored in PostgreSQL
5. A processing message is sent to Azure Service Bus
6. Worker reads message from queue
7. Worker downloads attachment from Blob Storage
8. Worker calls Document Intelligence for OCR / extraction
9. Worker calls Azure OpenAI / GPT Agent SDK for classification and field extraction
10. Validation layer checks completeness and business rules
11. Routing state is decided:
   - valid
   - needs_review
   - invalid
   - suspicious
12. Final structured and raw outputs are stored in PostgreSQL
13. Audit logs are written
14. Review UI/API exposes flagged items for manual review

---

## Architectural principle

The workflow should remain deterministic and backend-driven.

### Deterministic responsibilities
- orchestration
- persistence
- routing
- validation
- logging
- queue handling
- deployment structure

### AI responsibilities
- document classification
- structured field extraction
- normalization
- review recommendation

This keeps the solution aligned with the original project brief:
- controlled use of AI
- production-oriented design
- auditability
- human review
- observability
- scalability

---

## What is still missing from the current MVP

The main remaining gaps are:

- real mailbox integration
- real Blob Storage integration
- real Service Bus integration
- real Document Intelligence integration
- real Azure OpenAI / GPT Agent SDK integration
- retry handling
- failed item handling
- deployment manifests
- monitoring integration
- human review UI

---

## Summary

The current project is already structured in a way that supports a clean migration to Azure.

The most important architectural foundations are already present:
- API layer
- worker skeleton
- persistence
- queue concept
- review flow
- audit logging
- adapter-based infrastructure design

The next implementation steps should focus on replacing local adapters with Azure adapters one by one.
