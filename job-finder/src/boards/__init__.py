BOARD_REGISTRY: dict[str, type[BoardScraper]] = {}


def register_board(cls: type[BoardScraper]) -> type[BoardScraper]:
    BOARD_REGISTRY[cls.board_name] = cls
    return cls


def get_scraper(name: str) -> BoardScraper:
    cls = BOARD_REGISTRY.get(name)
    if cls is None:
        raise KeyError(f"Unknown board: {name}. Available: {list(BOARD_REGISTRY)}")
    return cls()
