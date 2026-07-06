from app.core.errors import AppError
from app.repositories.document_repository import DocumentRepository
from app.schemas.document import (
    DocumentListResponse,
    DocumentRecord,
    DocumentSearchResponse,
)


class DocumentSearchService:
    """Provides document retrieval and search operations for the API layer."""

    def __init__(self, repository: DocumentRepository | None = None) -> None:
        self.repository = repository or DocumentRepository()

    def get_document(self, document_id: int) -> DocumentRecord:
        record = self.repository.get_by_id(document_id)
        if record is None:
            raise AppError(
                "Document not found.",
                error_code="document_not_found",
                status_code=404,
                metadata={"document_id": document_id},
            )
        return record

    def list_documents(self, *, limit: int = 20, offset: int = 0) -> DocumentListResponse:
        items = self.repository.list_documents(limit=limit, offset=offset)
        normalized_limit = max(1, min(limit, 100))
        normalized_offset = max(0, offset)
        return DocumentListResponse(
            items=items,
            total=self.repository.count_documents(),
            limit=normalized_limit,
            offset=normalized_offset,
        )

    def search_documents(
        self,
        *,
        query: str,
        limit: int = 20,
        offset: int = 0,
    ) -> DocumentSearchResponse:
        normalized_query = query.strip()
        if not normalized_query:
            raise AppError(
                "Search query must not be empty.",
                error_code="empty_search_query",
                status_code=400,
            )

        items = self.repository.search(normalized_query, limit=limit, offset=offset)
        normalized_limit = max(1, min(limit, 100))
        normalized_offset = max(0, offset)
        return DocumentSearchResponse(
            query=normalized_query,
            items=items,
            total=self.repository.count_search_results(normalized_query),
            limit=normalized_limit,
            offset=normalized_offset,
        )
