from __future__ import annotations

from dataclasses import dataclass

from azure.ai.documentintelligence import DocumentIntelligenceClient
from azure.core.credentials import AzureKeyCredential
from azure.core.exceptions import AzureError

from app.core.config import Settings, get_settings
from app.core.errors import AppError


@dataclass(slots=True)
class ExtractedPage:
    page_number: int
    content: str


@dataclass(slots=True)
class DocumentExtractionResult:
    content: str
    pages: list[ExtractedPage]
    model_id: str


class DocumentIntelligenceService:
    """Extracts document text using Azure AI Document Intelligence."""

    def __init__(self, settings: Settings | None = None) -> None:
        self.settings = settings or get_settings()
        self._validate_settings()
        self._client = DocumentIntelligenceClient(
            endpoint=self.settings.azure_document_intelligence_endpoint,
            credential=AzureKeyCredential(self.settings.azure_document_intelligence_key),
        )

    def extract_text(
        self,
        *,
        content: bytes,
        content_type: str,
    ) -> DocumentExtractionResult:
        if not content:
            raise AppError(
                "Document content is empty.",
                error_code="empty_document_content",
                status_code=400,
            )

        try:
            poller = self._client.begin_analyze_document(
                model_id=self.settings.azure_document_intelligence_model_id,
                body=content,
                content_type=content_type,
            )
            result = poller.result()
        except AzureError as exc:
            raise AppError(
                "Failed to extract text with Azure AI Document Intelligence.",
                error_code="document_extraction_failed",
                status_code=502,
                metadata={"exception_type": exc.__class__.__name__},
            ) from exc

        pages = self._extract_pages(result.content or "", result.pages or [])
        full_content = (result.content or "").strip()
        if not full_content and pages:
            full_content = "\n\n".join(page.content for page in pages if page.content)

        return DocumentExtractionResult(
            content=full_content,
            pages=pages,
            model_id=self.settings.azure_document_intelligence_model_id,
        )

    @staticmethod
    def _extract_pages(full_content: str, pages: list[object]) -> list[ExtractedPage]:
        extracted_pages: list[ExtractedPage] = []

        for page in pages:
            page_content_parts: list[str] = []
            for line in getattr(page, "lines", []) or []:
                line_content = (getattr(line, "content", "") or "").strip()
                if line_content:
                    page_content_parts.append(line_content)

            page_content = "\n".join(page_content_parts).strip()
            if not page_content and full_content and len(pages) == 1:
                page_content = full_content.strip()

            extracted_pages.append(
                ExtractedPage(
                    page_number=getattr(page, "page_number", len(extracted_pages) + 1),
                    content=page_content,
                )
            )

        return extracted_pages

    def _validate_settings(self) -> None:
        if not self.settings.azure_document_intelligence_endpoint:
            raise AppError(
                "Azure Document Intelligence endpoint is not configured.",
                error_code="document_intelligence_not_configured",
                status_code=500,
            )
        if not self.settings.azure_document_intelligence_key:
            raise AppError(
                "Azure Document Intelligence key is not configured.",
                error_code="document_intelligence_not_configured",
                status_code=500,
            )
