from .interfaces import IContentService
from ..repositories.interfaces import IContentRepository
from ..models.content import ContentItem


class ContentService(IContentService):

    def __init__(self, repo: IContentRepository):
        self._repo = repo

    def get_content_by_id(self, item_id: str) -> ContentItem | None:
        return self._repo.get_by_id(item_id)

    def get_all_content(self) -> list[ContentItem]:
        return self._repo.get_all()

    def search_content(self, query: str) -> list[ContentItem]:
        return self._repo.search(query)

    def create_content(self, item: ContentItem) -> ContentItem:
        return self._repo.add(item)

    def update_content(self, item_id: str, updated_item: ContentItem) -> ContentItem | None:
        return self._repo.update(item_id, updated_item)

    def delete_content(self, item_id: str) -> bool:
        return self._repo.delete(item_id)

