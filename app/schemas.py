"""Pydantic schemas exposed by the API."""

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class AuthorCreate(BaseModel):
    name: str = Field(..., min_length=2, max_length=120, examples=["Victor Hugo"])


class AuthorRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str


class BookCreate(BaseModel):
    title: str = Field(..., min_length=2, max_length=200, examples=["Les Misérables"])
    category: str | None = Field(default=None, max_length=80, examples=["Roman"])
    total_copies: int = Field(default=1, ge=1, le=100)
    author_id: int


class BookUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=2, max_length=200)
    category: str | None = Field(default=None, max_length=80)
    total_copies: int | None = Field(default=None, ge=1, le=100)
    author_id: int | None = None


class BookRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    category: str | None
    total_copies: int
    available_copies: int
    author_id: int


class LoanCreate(BaseModel):
    book_id: int
    borrower_name: str = Field(..., min_length=2, max_length=120, examples=["Amina El Fassi"])


class LoanRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    book_id: int
    borrower_name: str
    borrowed_at: datetime
    returned_at: datetime | None


class HealthRead(BaseModel):
    status: str
    service: str
