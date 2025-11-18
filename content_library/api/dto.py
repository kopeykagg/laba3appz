from pydantic import BaseModel, Field
from typing import Optional


class ContentItemBase(BaseModel):
    title: str = Field(..., description="Title of the content item", example="Python Programming Guide")
    format: str = Field(..., description="Content format: 'book', 'video', 'audio', or 'document'", example="book")
    location: str = Field(..., description="Location or path to the content", example="/books/python-guide.pdf")


class ContentItemCreate(ContentItemBase):
    author: Optional[str] = Field(None, description="Author name (required for 'book' format)", example="John Doe")
    isbn: Optional[str] = Field(None, description="ISBN number (for 'book' format)", example="978-0123456789")
    duration_seconds: Optional[int] = Field(None, description="Duration in seconds (required for 'video' and 'audio' formats)", example=3600)
    resolution: Optional[str] = Field(None, description="Video resolution (for 'video' format)", example="1080p")
    artist: Optional[str] = Field(None, description="Artist name (required for 'audio' format)", example="The Beatles")
    album: Optional[str] = Field(None, description="Album name (for 'audio' format)", example="Abbey Road")


class ContentItemView(ContentItemCreate):
    id: str

    class Config:
        from_attributes = True

