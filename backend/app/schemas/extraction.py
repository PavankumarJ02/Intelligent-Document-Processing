from pydantic import BaseModel, Field


class ExtractedPageResponse(BaseModel):
    page_number: int = Field(ge=1)
    content: str


class DocumentExtractionResponse(BaseModel):
    content: str
    pages: list[ExtractedPageResponse]
    model_id: str = Field(min_length=1, max_length=255)
