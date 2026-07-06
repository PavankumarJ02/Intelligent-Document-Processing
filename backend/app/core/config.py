from functools import lru_cache
from pathlib import Path

from pydantic import AliasChoices, Field, computed_field
from pydantic_settings import BaseSettings, SettingsConfigDict


BASE_DIR = Path(__file__).resolve().parents[3]


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    app_name: str = "Intelligent Document Processing API"
    app_version: str = "0.1.0"
    debug: bool = False
    api_prefix: str = "/api/v1"
    max_upload_size_bytes: int = Field(
        default=20 * 1024 * 1024,
        validation_alias=AliasChoices("MAX_UPLOAD_SIZE_BYTES"),
    )
    sqlite_db_path: Path = BASE_DIR / "backend" / "app.db"
    uploads_dir: Path = BASE_DIR / "uploads"
    azure_blob_connection_string: str | None = Field(
        default=None,
        validation_alias=AliasChoices("AZURE_BLOB_CONNECTION_STRING"),
    )
    azure_blob_container_name: str | None = Field(
        default=None,
        validation_alias=AliasChoices("AZURE_BLOB_CONTAINER_NAME"),
    )
    azure_blob_create_container_if_missing: bool = Field(
        default=True,
        validation_alias=AliasChoices("AZURE_BLOB_CREATE_CONTAINER_IF_MISSING"),
    )
    azure_document_intelligence_endpoint: str | None = Field(
        default=None,
        validation_alias=AliasChoices("AZURE_DOCUMENT_INTELLIGENCE_ENDPOINT"),
    )
    azure_document_intelligence_key: str | None = Field(
        default=None,
        validation_alias=AliasChoices("AZURE_DOCUMENT_INTELLIGENCE_KEY"),
    )
    azure_document_intelligence_model_id: str = Field(
        default="prebuilt-read",
        validation_alias=AliasChoices("AZURE_DOCUMENT_INTELLIGENCE_MODEL_ID"),
    )
    azure_language_endpoint: str | None = Field(
        default=None,
        validation_alias=AliasChoices("AZURE_LANGUAGE_ENDPOINT"),
    )
    azure_language_key: str | None = Field(
        default=None,
        validation_alias=AliasChoices("AZURE_LANGUAGE_KEY"),
    )
    azure_language_default_language: str = Field(
        default="en",
        validation_alias=AliasChoices("AZURE_LANGUAGE_DEFAULT_LANGUAGE"),
    )
    azure_search_endpoint: str | None = Field(
        default=None,
        validation_alias=AliasChoices("AZURE_SEARCH_ENDPOINT"),
    )
    azure_search_key: str | None = Field(
        default=None,
        validation_alias=AliasChoices("AZURE_SEARCH_KEY"),
    )
    azure_search_index_name: str | None = Field(
        default=None,
        validation_alias=AliasChoices("AZURE_SEARCH_INDEX_NAME"),
    )

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    @computed_field
    @property
    def sqlite_db_url(self) -> str:
        return f"sqlite:///{self.sqlite_db_path.as_posix()}"


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()
