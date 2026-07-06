from pydantic import BaseModel, Field


class BlobUploadResponse(BaseModel):
    blob_name: str = Field(max_length=1024)
    blob_url: str = Field(max_length=2048)
    content_type: str = Field(max_length=255)
    size_bytes: int = Field(ge=1)
