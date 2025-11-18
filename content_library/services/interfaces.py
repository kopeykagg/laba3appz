from abc import ABC, abstractmethod
from ..models.content import ContentItem


class IContentService(ABC):

    @abstractmethod
    def get_content_by_id(self, item_id: str) -> ContentItem | None:
        pass

    @abstractmethod
    def get_all_content(self) -> list[ContentItem]:
        pass

    @abstractmethod
    def search_content(self, query: str) -> list[ContentItem]:
        pass

    @abstractmethod
    def create_content(self, item: ContentItem) -> ContentItem:
        pass

    @abstractmethod
    def update_content(self, item_id: str, updated_item: ContentItem) -> ContentItem | None:
        pass

    @abstractmethod
    def delete_content(self, item_id: str) -> bool:
        pass

