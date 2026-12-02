from abc import ABC, abstractmethod
from dataclasses import dataclass, field


@dataclass
class RawOffer:
    source_url: str
    board: str
    raw_html: str | None = None
    raw_text: str | None = field(default=None)


class BoardScraper(ABC):
    board_name: str = ""
    base_url: str = ""

    @abstractmethod
    def search(self, query: str, location: str = "") -> list[RawOffer]: ...

    @abstractmethod
    def get_detail(self, url: str) -> RawOffer: ...
