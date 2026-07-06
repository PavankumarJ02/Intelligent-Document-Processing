from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from uuid import uuid4

from azure.core.exceptions import AzureError, ResourceExistsError
from azure.storage.blob import BlobServiceClient, ContentSettings

from app.core.config import Settings, get_settings
from app.core.errors import AppError


_FILENAME_SANITIZER = re.compile(r"[^A-Za-z0-9._-]+")


@dataclass(slots=True)
class BlobUploadResult:
    blob_name: str
    blob_url: str
    content_type: str
    size_bytes: int


class BlobStorageService:
    """Handles document persistence in Azure Blob Storage."""

    def __init__(self, settings: Settings | None = None) -> None:
        self.settings = settings or get_settings()
        self._validate_settings()
        self._service_client = BlobServiceClient.from_connection_string(
            self.settings.azure_blob_connection_string
        )
        self._container_client = self._service_client.get_container_client(
            self.settings.azure_blob_container_name
        )

    def ensure_container(self) -> None:
        try:
            self._container_client.create_container()
        except ResourceExistsError:
            return
        except AzureError as exc:
            raise AppError(
                "Unable to initialize Azure Blob Storage container.",
                error_code="blob_container_initialization_failed",
                status_code=500,
                metadata={"exception_type": exc.__class__.__name__},
            ) from exc

    def upload_document(
        self,
        *,
        filename: str,
        content: bytes,
        content_type: str,
    ) -> BlobUploadResult:
        if not content:
            raise AppError(
                "Uploaded file is empty.",
                error_code="empty_file",
                status_code=400,
            )

        blob_name = self.build_blob_name(filename)
        content_settings = ContentSettings(content_type=content_type)

        try:
            blob_client = self._container_client.get_blob_client(blob_name)
            blob_client.upload_blob(
                content,
                overwrite=False,
                content_settings=content_settings,
            )
        except ResourceExistsError as exc:
            raise AppError(
                "A blob with the generated name already exists. Retry the upload.",
                error_code="blob_name_conflict",
                status_code=409,
                metadata={"blob_name": blob_name},
            ) from exc
        except AzureError as exc:
            raise AppError(
                "Failed to upload the document to Azure Blob Storage.",
                error_code="blob_upload_failed",
                status_code=502,
                metadata={
                    "blob_name": blob_name,
                    "exception_type": exc.__class__.__name__,
                },
            ) from exc

        return BlobUploadResult(
            blob_name=blob_name,
            blob_url=blob_client.url,
            content_type=content_type,
            size_bytes=len(content),
        )

    @staticmethod
    def build_blob_name(filename: str) -> str:
        original_name = Path(filename).name.strip()
        if not original_name:
            raise AppError(
                "Filename is required for blob storage.",
                error_code="invalid_filename",
                status_code=400,
            )

        stem = Path(original_name).stem or "document"
        suffix = Path(original_name).suffix.lower()
        sanitized_stem = _FILENAME_SANITIZER.sub("-", stem).strip("-._")
        if not sanitized_stem:
            sanitized_stem = "document"

        timestamp = datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ")
        unique_id = uuid4().hex
        return f"documents/{timestamp}-{unique_id}-{sanitized_stem}{suffix}"

    def _validate_settings(self) -> None:
        if not self.settings.azure_blob_connection_string:
            raise AppError(
                "Azure Blob Storage connection string is not configured.",
                error_code="blob_storage_not_configured",
                status_code=500,
            )
        if not self.settings.azure_blob_container_name:
            raise AppError(
                "Azure Blob Storage container name is not configured.",
                error_code="blob_storage_not_configured",
                status_code=500,
            )
