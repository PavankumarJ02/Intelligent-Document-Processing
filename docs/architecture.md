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

## Planned Modules

1. Azure Blob Storage integration for source files
2. Azure AI Document Intelligence extraction service
3. Azure AI Language entity extraction service
4. Ingestion API that coordinates upload, extraction, and persistence
5. Search API across filename and extracted text
6. Frontend for upload and search workflows

## Runtime Notes

- The backend entrypoint is `backend/app/main.py`
- The API currently exposes `GET /api/v1/health`
- Configuration is loaded from environment variables or a local `.env` file
- The uploads directory is created automatically at application startup
