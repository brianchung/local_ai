from abc import ABC, abstractmethod
from dataclasses import dataclass
@dataclass
class SearchResult:
    title: str
    url: str
    content: str
    provider: str
class SearchProvider(ABC):
    @abstractmethod
    def search(self, query, limit): ...
