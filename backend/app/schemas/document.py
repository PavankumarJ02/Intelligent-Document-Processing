from datetime import datetime
from typing import Any, Literal

from pydantic import BaseModel, Field


DocumentStatus = Literal[
    "uploaded",
    "stored",
    "processing",
    "processed",
    "failed",
]


class DocumentCreate(BaseModel):
    filename: str = Field(min_length=1, max_length=512)
    content_type: str = Field(min_length=1, max_length=255)
    blob_name: str | None = Field(default=None, max_length=1024)
    blob_url: str | None = Field(default=None, max_length=2048)
    extracted_text: str | None = None
    entities: dict[str, Any] | None = None
    status: DocumentStatus = "uploaded"
    error_message: str | None = Field(default=None, max_length=4000)


class DocumentUpdate(BaseModel):
    blob_name: str | None = Field(default=None, max_length=1024)
    blob_url: str | None = Field(default=None, max_length=2048)
    extracted_text: str | None = None
    entities: dict[str, Any] | None = None
    status: DocumentStatus | None = None
    error_message: str | None = Field(default=None, max_length=4000)


class DocumentRecord(BaseModel):
    id: int
    filename: str
    content_type: str
    blob_name: str | None = None
    blob_url: str | None = None
    extracted_text: str | None = None
    entities: dict[str, Any] | None = None
    status: DocumentStatus
    error_message: str | None = None
    created_at: datetime
    updated_at: datetime


class DocumentSearchResult(DocumentRecord):
    pass
