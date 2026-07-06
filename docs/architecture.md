# Architecture Overview

## Current Module

Module 1 establishes the backend runtime foundation for the Intelligent Document Processing system:

- FastAPI application bootstrap
- Centralized environment-based configuration
- Consistent API error responses
- Health endpoint for runtime verification
- Base repository structure for backend, frontend, docs, and uploads

Module 2 adds the SQLite persistence layer:

- Automatic database initialization at application startup
- A `documents` table for file and extraction metadata
- Indexed filename and status columns for common lookups
- A repository layer for create, read, list, search, and update operations

Module 3 adds Azure Blob Storage integration:

- A dedicated storage service for Azure Blob uploads
- Runtime validation for required Blob Storage settings
- Container auto-creation during startup when enabled
- Safe, unique blob naming for uploaded documents
- Structured upload result metadata for repository persistence

Module 4 adds Azure AI Document Intelligence extraction:

- A dedicated extraction service around Azure Document Intelligence
- Runtime validation for endpoint, key, and model configuration
- Text extraction from raw document bytes using the configured model
- Normalized full-document and per-page extraction results
- Structured application errors for upstream API handling

Module 5 adds Azure AI Language entity extraction:

- A dedicated language service for named entity recognition
- Runtime validation for Azure AI Language endpoint and key
- Normalized entity results with category, confidence, and offsets
- Grouped summaries for names, dates, amounts, addresses, organizations, and locations
- Structured error handling for Azure Language failures

Module 6 adds the ingestion API orchestration:

- A dedicated orchestration service that coordinates upload, extraction, and persistence
- `POST /api/v1/documents` for end-to-end document ingestion
- Validation for filename, content type, empty files, and max upload size
- Status transitions across `uploaded`, `stored`, `processing`, `processed`, and `failed`
- Persisted extraction payloads that include raw entities, grouped entities, model metadata, and page data

Module 7 adds document search and retrieval APIs:

- `GET /api/v1/documents` for paginated document listing
- `GET /api/v1/documents/{document_id}` for document retrieval by ID
- `GET /api/v1/documents/search?q=...` for searching filename and extracted text
- Total-count responses to support frontend pagination
- Search and pagination validation with clean 4xx errors

## Planned Modules

1. Frontend for upload and search workflows

## Runtime Notes

- The backend entrypoint is `backend/app/main.py`
- The API currently exposes `GET /api/v1/health`, `POST /api/v1/documents`, `GET /api/v1/documents`, `GET /api/v1/documents/{document_id}`, and `GET /api/v1/documents/search`
- Configuration is loaded from environment variables or a local `.env` file
- The uploads directory is created automatically at application startup
