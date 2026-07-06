from __future__ import annotations

from dataclasses import asdict

from app.core.errors import AppError
from app.repositories.document_repository import DocumentRepository
from app.schemas.document import DocumentCreate, DocumentRecord, DocumentUpdate
from app.services.document_intelligence import DocumentIntelligenceService
from app.services.language import LanguageEntityService
from app.services.storage import BlobStorageService


class DocumentIngestionService:
    """Coordinates blob upload, text extraction, entity extraction, and persistence."""

    def __init__(
        self,
        *,
        repository: DocumentRepository | None = None,
        storage_service: BlobStorageService | None = None,
        document_intelligence_service: DocumentIntelligenceService | None = None,
        language_service: LanguageEntityService | None = None,
    ) -> None:
        self.repository = repository or DocumentRepository()
        self.storage_service = storage_service or BlobStorageService()
        self.document_intelligence_service = (
            document_intelligence_service or DocumentIntelligenceService()
        )
        self.language_service = language_service or LanguageEntityService()

    def ingest_document(
        self,
        *,
        filename: str,
        content_type: str,
        content: bytes,
    ) -> DocumentRecord:
        record = self.repository.create(
            DocumentCreate(
                filename=filename,
                content_type=content_type,
                status="uploaded",
            )
        )

        try:
            upload_result = self.storage_service.upload_document(
                filename=filename,
                content=content,
                content_type=content_type,
            )
            record = self._require_record(
                self.repository.update(
                    record.id,
                    DocumentUpdate(
                        blob_name=upload_result.blob_name,
                        blob_url=upload_result.blob_url,
                        status="stored",
                        error_message=None,
                    ),
                ),
                record.id,
            )

            record = self._require_record(
                self.repository.update(
                    record.id,
                    DocumentUpdate(
                        status="processing",
                        error_message=None,
                    ),
                ),
                record.id,
            )

            extraction_result = self.document_intelligence_service.extract_text(
                content=content,
                content_type=content_type,
            )
            entity_result = self.language_service.extract_entities(text=extraction_result.content)
            entities_payload = {
                "entities": [asdict(entity) for entity in entity_result.entities],
                "grouped_entities": entity_result.grouped_entities,
                "document_intelligence_model_id": extraction_result.model_id,
                "page_count": len(extraction_result.pages),
                "pages": [asdict(page) for page in extraction_result.pages],
            }

            return self._require_record(
                self.repository.update(
                    record.id,
                    DocumentUpdate(
                        extracted_text=extraction_result.content,
                        entities=entities_payload,
                        status="processed",
                        error_message=None,
                    ),
                ),
                record.id,
            )
        except AppError as exc:
            self._mark_failed(record.id, exc.detail)
            raise
        except Exception as exc:
            self._mark_failed(record.id, str(exc))
            raise

    def _mark_failed(self, document_id: int, error_message: str) -> None:
        self.repository.update(
            document_id,
            DocumentUpdate(
                status="failed",
                error_message=error_message[:4000],
            ),
        )

    @staticmethod
    def _require_record(record: DocumentRecord | None, document_id: int) -> DocumentRecord:
        if record is None:
            raise AppError(
                "Document state could not be updated.",
                error_code="document_persistence_failed",
                status_code=500,
                metadata={"document_id": document_id},
            )
        return record
