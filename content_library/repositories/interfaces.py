from abc import ABC, abstractmethod
from ..models.content import ContentItem


class IContentRepository(ABC):

    @abstractmethod
    def get_by_id(self, item_id: str) -> ContentItem | None:
        pass

    @abstractmethod
    def get_all(self) -> list[ContentItem]:
        pass

    @abstractmethod
    def search(self, query: str) -> list[ContentItem]:
        pass

    @abstractmethod
    def add(self, item: ContentItem) -> ContentItem:
        pass

    @abstractmethod
    def update(self, item_id: str, updated_item: ContentItem) -> ContentItem | None:
        pass

    @abstractmethod
    def delete(self, item_id: str) -> bool:
        pass

