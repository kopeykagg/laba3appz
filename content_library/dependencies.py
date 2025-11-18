from fastapi import Depends
from functools import lru_cache

from .repositories.interfaces import IContentRepository
from .repositories.memory_repository import InMemoryContentRepository
from .services.interfaces import IContentService
from .services.content_service import ContentService


@lru_cache
def get_repository() -> IContentRepository:
    return InMemoryContentRepository()


def get_service(repo: IContentRepository = Depends(get_repository)) -> IContentService:
    return ContentService(repo)

