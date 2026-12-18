from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, model_validator


class BookCreate(BaseModel):
    title: str = Field(min_length=1, max_length=255)
    author: str = Field(min_length=1, max_length=150)
    isbn: str = Field(min_length=10, max_length=20)
    publisher: str | None = Field(default=None, max_length=150)
    category: str | None = Field(default=None, max_length=100)
    description: str | None = None
    published_year: int | None = Field(default=None, ge=1000, le=2100)
    total_copies: int = Field(default=1, ge=1)


class BookUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=255)
    author: str | None = Field(default=None, min_length=1, max_length=150)
    isbn: str | None = Field(default=None, min_length=10, max_length=20)
    publisher: str | None = Field(default=None, max_length=150)
    category: str | None = Field(default=None, max_length=100)
    description: str | None = None
    published_year: int | None = Field(default=None, ge=1000, le=2100)
    total_copies: int | None = Field(default=None, ge=1)

    @model_validator(mode="after")
    def validate_not_empty(self):
        if not self.model_fields_set:
            raise ValueError("At least one field must be provided")
        return self


class BookResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    author: str
    isbn: str
    publisher: str | None
    category: str | None
    description: str | None
    published_year: int | None
    total_copies: int
    available_copies: int
    created_at: datetime
