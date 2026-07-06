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

## Planned Modules

1. Azure AI Language entity extraction service
2. Ingestion API that coordinates upload, extraction, and persistence
3. Search API across filename and extracted text
4. Frontend for upload and search workflows

## Runtime Notes

- The backend entrypoint is `backend/app/main.py`
- The API currently exposes `GET /api/v1/health`
- Configuration is loaded from environment variables or a local `.env` file
- The uploads directory is created automatically at application startup
