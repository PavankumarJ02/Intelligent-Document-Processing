# Architecture Overview

## Current Module

Module 1 establishes the backend runtime foundation for the Intelligent Document Processing system:

- FastAPI application bootstrap
- Centralized environment-based configuration
- Consistent API error responses
- Health endpoint for runtime verification
- Base repository structure for backend, frontend, docs, and uploads

## Planned Modules

1. SQLite persistence layer for document metadata
2. Azure Blob Storage integration for source files
3. Azure AI Document Intelligence extraction service
4. Azure AI Language entity extraction service
5. Ingestion API that coordinates upload, extraction, and persistence
6. Search API across filename and extracted text
7. Frontend for upload and search workflows

## Runtime Notes

- The backend entrypoint is `backend/app/main.py`
- The API currently exposes `GET /api/v1/health`
- Configuration is loaded from environment variables or a local `.env` file
- The uploads directory is created automatically at application startup
