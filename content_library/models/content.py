from dataclasses import dataclass
from uuid import uuid4


@dataclass
class ContentItem:
    id: str
    title: str
    format: str
    location: str

    def __post_init__(self):
        if not self.id:
            self.id = str(uuid4())


@dataclass
class Book(ContentItem):
    author: str
    isbn: str | None = None

    def __post_init__(self):
        super().__post_init__()
        self.format = "book"


@dataclass
class Video(ContentItem):
    duration_seconds: int
    resolution: str | None = None

    def __post_init__(self):
        super().__post_init__()
        self.format = "video"


@dataclass
class Audio(ContentItem):
    artist: str
    duration_seconds: int
    album: str | None = None

    def __post_init__(self):
        super().__post_init__()
        self.format = "audio"


@dataclass
class Document(ContentItem):
    
    def __post_init__(self):
        super().__post_init__()
        self.format = "document"

