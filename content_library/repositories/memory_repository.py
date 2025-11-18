from uuid import uuid4
from .interfaces import IContentRepository
from ..models.content import ContentItem, Book, Audio


class InMemoryContentRepository(IContentRepository):

    def __init__(self):
        self._storage: dict[str, ContentItem] = {}

    def get_by_id(self, item_id: str) -> ContentItem | None:
        return self._storage.get(item_id)

    def get_all(self) -> list[ContentItem]:
        return list(self._storage.values())

    def search(self, query: str) -> list[ContentItem]:
        query_lower = query.lower()
        results = []

        for item in self._storage.values():
            if query_lower in item.title.lower():
                results.append(item)
                continue

            if isinstance(item, Book) and item.author:
                if query_lower in item.author.lower():
                    results.append(item)
                    continue

            if isinstance(item, Audio) and item.artist:
                if query_lower in item.artist.lower():
                    results.append(item)
                    continue

        return results

    def add(self, item: ContentItem) -> ContentItem:
        if not item.id:
            item.id = str(uuid4())
        self._storage[item.id] = item
        return item

    def update(self, item_id: str, updated_item: ContentItem) -> ContentItem | None:
        if item_id not in self._storage:
            return None
        updated_item.id = item_id
        self._storage[item_id] = updated_item
        return updated_item

    def delete(self, item_id: str) -> bool:
        if item_id in self._storage:
            del self._storage[item_id]
            return True
        return False

