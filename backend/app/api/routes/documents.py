from fastapi import APIRouter, File, Query, UploadFile, status

from app.core.config import get_settings
from app.core.errors import AppError
from app.schemas.document import DocumentListResponse, DocumentRecord, DocumentSearchResponse
from app.services.ingestion import DocumentIngestionService
from app.services.search import DocumentSearchService


router = APIRouter(prefix="/documents", tags=["documents"])

_ALLOWED_CONTENT_TYPES = {
    "application/pdf",
    "image/bmp",
    "image/heic",
    "image/heif",
    "image/jpeg",
    "image/png",
    "image/tiff",
}


@router.post(
    "",
    response_model=DocumentRecord,
    status_code=status.HTTP_201_CREATED,
    summary="Upload and process a document",
)
async def upload_document(file: UploadFile = File(...)) -> DocumentRecord:
    settings = get_settings()
    filename = (file.filename or "").strip()
    content_type = (file.content_type or "").strip().lower()

    if not filename:
        raise AppError(
            "The uploaded file must include a filename.",
            error_code="missing_filename",
            status_code=400,
        )

    if content_type not in _ALLOWED_CONTENT_TYPES:
        raise AppError(
            "Unsupported file type. Only PDF and common image formats are accepted.",
            error_code="unsupported_file_type",
            status_code=415,
            metadata={"content_type": content_type},
        )

    content = await file.read()
    if not content:
        raise AppError(
            "The uploaded file is empty.",
            error_code="empty_file",
            status_code=400,
        )

    if len(content) > settings.max_upload_size_bytes:
        raise AppError(
            "The uploaded file exceeds the maximum allowed size.",
            error_code="file_too_large",
            status_code=413,
            metadata={
                "max_upload_size_bytes": settings.max_upload_size_bytes,
                "uploaded_size_bytes": len(content),
            },
        )

    service = DocumentIngestionService()
    return service.ingest_document(
        filename=filename,
        content_type=content_type,
        content=content,
    )


@router.get(
    "",
    response_model=DocumentListResponse,
    summary="List ingested documents",
)
async def list_documents(
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
) -> DocumentListResponse:
    service = DocumentSearchService()
    return service.list_documents(limit=limit, offset=offset)


@router.get(
    "/search",
    response_model=DocumentSearchResponse,
    summary="Search documents by filename or extracted text",
)
async def search_documents(
    q: str = Query(..., min_length=1, description="Search query"),
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
) -> DocumentSearchResponse:
    service = DocumentSearchService()
    return service.search_documents(query=q, limit=limit, offset=offset)


@router.get(
    "/{document_id}",
    response_model=DocumentRecord,
    summary="Get a document by ID",
)
async def get_document(document_id: int) -> DocumentRecord:
    service = DocumentSearchService()
    return service.get_document(document_id)
