from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal, InvalidOperation

from azure.ai.textanalytics import TextAnalyticsClient
from azure.core.credentials import AzureKeyCredential
from azure.core.exceptions import AzureError

from app.core.config import Settings, get_settings
from app.core.errors import AppError


@dataclass(slots=True)
class ExtractedEntity:
    text: str
    category: str
    subcategory: str | None
    confidence_score: float
    offset: int | None
    length: int | None


@dataclass(slots=True)
class EntityExtractionResult:
    entities: list[ExtractedEntity]
    grouped_entities: dict[str, list[str]]


class LanguageEntityService:
    """Extracts and normalizes entities using Azure AI Language."""

    def __init__(self, settings: Settings | None = None) -> None:
        self.settings = settings or get_settings()
        self._validate_settings()
        self._client = TextAnalyticsClient(
            endpoint=self.settings.azure_language_endpoint,
            credential=AzureKeyCredential(self.settings.azure_language_key),
        )

    def extract_entities(self, *, text: str) -> EntityExtractionResult:
        normalized_text = text.strip()
        if not normalized_text:
            raise AppError(
                "Extracted text is empty and cannot be analyzed for entities.",
                error_code="empty_extracted_text",
                status_code=400,
            )

        try:
            response = self._client.recognize_entities(
                documents=[normalized_text],
                language=self.settings.azure_language_default_language,
            )
        except AzureError as exc:
            raise AppError(
                "Failed to extract entities with Azure AI Language.",
                error_code="entity_extraction_failed",
                status_code=502,
                metadata={"exception_type": exc.__class__.__name__},
            ) from exc

        if not response:
            return EntityExtractionResult(entities=[], grouped_entities=self._empty_groups())

        document_result = response[0]
        if getattr(document_result, "is_error", False):
            raise AppError(
                "Azure AI Language returned an error for the document text.",
                error_code="entity_extraction_failed",
                status_code=502,
                metadata={
                    "error_code": getattr(getattr(document_result, "error", None), "code", None),
                    "message": getattr(getattr(document_result, "error", None), "message", None),
                },
            )

        entities = [
            ExtractedEntity(
                text=entity.text,
                category=entity.category,
                subcategory=entity.subcategory,
                confidence_score=entity.confidence_score,
                offset=getattr(entity, "offset", None),
                length=getattr(entity, "length", None),
            )
            for entity in document_result.entities
        ]

        return EntityExtractionResult(
            entities=entities,
            grouped_entities=self._group_entities(entities),
        )

    def _group_entities(self, entities: list[ExtractedEntity]) -> dict[str, list[str]]:
        groups = self._empty_groups()

        for entity in entities:
            value = entity.text.strip()
            if not value:
                continue

            category = entity.category.lower()
            subcategory = (entity.subcategory or "").lower()

            if category == "person":
                self._append_unique(groups["names"], value)
            elif category == "date":
                self._append_unique(groups["dates"], value)
            elif category in {"quantity", "number"} and self._looks_like_amount(value, subcategory):
                self._append_unique(groups["amounts"], value)
            elif category == "address":
                self._append_unique(groups["addresses"], value)
            elif category == "organization":
                self._append_unique(groups["organizations"], value)
            elif category == "location":
                self._append_unique(groups["locations"], value)

        return groups

    @staticmethod
    def _empty_groups() -> dict[str, list[str]]:
        return {
            "names": [],
            "dates": [],
            "amounts": [],
            "addresses": [],
            "organizations": [],
            "locations": [],
        }

    @staticmethod
    def _append_unique(bucket: list[str], value: str) -> None:
        if value not in bucket:
            bucket.append(value)

    @staticmethod
    def _looks_like_amount(value: str, subcategory: str) -> bool:
        if "currency" in subcategory:
            return True

        compact = value.replace(",", "").replace(" ", "")
        uppercase_value = value.upper()
        if "$" in value or any(code in uppercase_value for code in ("USD", "EUR", "GBP", "INR")):
            return True

        try:
            Decimal(compact)
            return True
        except InvalidOperation:
            return False

    def _validate_settings(self) -> None:
        if not self.settings.azure_language_endpoint:
            raise AppError(
                "Azure AI Language endpoint is not configured.",
                error_code="language_service_not_configured",
                status_code=500,
            )
        if not self.settings.azure_language_key:
            raise AppError(
                "Azure AI Language key is not configured.",
                error_code="language_service_not_configured",
                status_code=500,
            )
