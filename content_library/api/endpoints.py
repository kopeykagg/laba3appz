from fastapi import APIRouter, Depends, HTTPException, status, Query
from typing import List
from .dto import ContentItemCreate, ContentItemView
from ..services.interfaces import IContentService
from ..models.content import ContentItem, Book, Video, Audio, Document
from ..dependencies import get_service

router = APIRouter(prefix="/api/content", tags=["Content"])


def _dto_to_model(dto: ContentItemCreate, item_id: str | None = None) -> ContentItem:
    if dto.format == "book":
        if not dto.author:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Author is required for book format"
            )
        return Book(
            id=item_id or "",
            title=dto.title,
            format="",
            location=dto.location,
            author=dto.author,
            isbn=dto.isbn
        )
    elif dto.format == "video":
        if dto.duration_seconds is None:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="duration_seconds is required for video format"
            )
        return Video(
            id=item_id or "",
            title=dto.title,
            format="",
            location=dto.location,
            duration_seconds=dto.duration_seconds,
            resolution=dto.resolution
        )
    elif dto.format == "audio":
        if not dto.artist:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Artist is required for audio format"
            )
        if dto.duration_seconds is None:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="duration_seconds is required for audio format"
            )
        return Audio(
            id=item_id or "",
            title=dto.title,
            format="",
            location=dto.location,
            artist=dto.artist,
            album=dto.album,
            duration_seconds=dto.duration_seconds
        )
    elif dto.format == "document":
        return Document(
            id=item_id or "",
            title=dto.title,
            format="",
            location=dto.location
        )
    else:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Unknown format: {dto.format}. Supported formats: book, video, audio, document"
        )


def _model_to_dto(model: ContentItem) -> ContentItemView:
    dto_data = {
        "id": model.id,
        "title": model.title,
        "format": model.format,
        "location": model.location,
        "author": None,
        "isbn": None,
        "duration_seconds": None,
        "resolution": None,
        "artist": None,
        "album": None
    }

    if isinstance(model, Book):
        dto_data["author"] = model.author
        dto_data["isbn"] = model.isbn
    elif isinstance(model, Video):
        dto_data["duration_seconds"] = model.duration_seconds
        dto_data["resolution"] = model.resolution
    elif isinstance(model, Audio):
        dto_data["artist"] = model.artist
        dto_data["album"] = model.album
        dto_data["duration_seconds"] = model.duration_seconds

    return ContentItemView(**dto_data)


@router.get("/", response_model=List[ContentItemView])
async def get_all_content_items(
    service: IContentService = Depends(get_service)
):
    items = service.get_all_content()
    return [_model_to_dto(item) for item in items]


@router.get("/search", response_model=List[ContentItemView])
async def search_content_items(
    query: str = Query(..., description="Search query"),
    service: IContentService = Depends(get_service)
):
    items = service.search_content(query)
    return [_model_to_dto(item) for item in items]


@router.get("/{item_id}", response_model=ContentItemView)
async def get_content_item_by_id(
    item_id: str,
    service: IContentService = Depends(get_service)
):
    item = service.get_content_by_id(item_id)
    if not item:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Content item with id {item_id} not found"
        )
    return _model_to_dto(item)


@router.post(
    "/",
    response_model=ContentItemView,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new content item",
    description=""
)
async def create_content_item(
    item: ContentItemCreate,
    service: IContentService = Depends(get_service)
):
    model = _dto_to_model(item)
    created_item = service.create_content(model)
    return _model_to_dto(created_item)


@router.put("/{item_id}", response_model=ContentItemView)
async def update_content_item(
    item_id: str,
    item: ContentItemCreate,
    service: IContentService = Depends(get_service)
):
    existing_item = service.get_content_by_id(item_id)
    if not existing_item:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Content item with id {item_id} not found"
        )

    model = _dto_to_model(item, item_id)
    updated_item = service.update_content(item_id, model)
    if not updated_item:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Content item with id {item_id} not found"
        )
    return _model_to_dto(updated_item)


@router.delete("/{item_id}")
async def delete_content_item(
    item_id: str,
    service: IContentService = Depends(get_service)
):
    success = service.delete_content(item_id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Content item with id {item_id} not found"
        )
    return {"success": True}

