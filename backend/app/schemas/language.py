from pydantic import BaseModel, Field


class ExtractedEntityResponse(BaseModel):
    text: str = Field(min_length=1)
    category: str = Field(min_length=1, max_length=255)
    subcategory: str | None = Field(default=None, max_length=255)
    confidence_score: float = Field(ge=0, le=1)
    offset: int | None = Field(default=None, ge=0)
    length: int | None = Field(default=None, ge=0)


class GroupedEntityResponse(BaseModel):
    names: list[str]
    dates: list[str]
    amounts: list[str]
    addresses: list[str]
    organizations: list[str]
    locations: list[str]


class EntityExtractionResponse(BaseModel):
    entities: list[ExtractedEntityResponse]
    grouped_entities: GroupedEntityResponse
