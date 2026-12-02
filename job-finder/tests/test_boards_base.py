import pytest

from src.boards import BOARD_REGISTRY, get_scraper, register_board
from src.boards.base import BoardScraper, RawOffer


class TestRawOffer:
    def test_minimal_fields(self):
        offer = RawOffer(source_url="https://example.com/job", board="test")
        assert offer.source_url == "https://example.com/job"
        assert offer.board == "test"
        assert offer.raw_html is None
        assert offer.raw_text is None

    def test_all_fields(self):
        offer = RawOffer(
            source_url="https://example.com/job",
            board="test",
            raw_html="<html>",
            raw_text="some text",
        )
        assert offer.raw_html == "<html>"
        assert offer.raw_text == "some text"

    def test_is_dataclass(self):
        assert hasattr(RawOffer, "__dataclass_fields__")


class TestBoardScraperABC:
    def test_cannot_instantiate_abc(self):
        with pytest.raises(TypeError):
            BoardScraper()  # type: ignore

    def test_subclass_must_implement_abstract(self):
        class Missing(BoardScraper):
            pass

        with pytest.raises(TypeError):
            Missing()  # type: ignore

    def test_concrete_subclass_works(self):
        class Concrete(BoardScraper):
            board_name = "test"
            base_url = "https://example.com"

            def search(self, query, location=""):
                return [RawOffer(source_url="https://example.com/job", board="test")]

            def get_detail(self, url):
                return RawOffer(source_url=url, board="test")

        scraper = Concrete()
        results = scraper.search("python")
        assert len(results) == 1
        assert results[0].board == "test"

        detail = scraper.get_detail("https://example.com/job/1")
        assert detail.source_url == "https://example.com/job/1"


class TestBoardRegistration:
    def test_register_board_decorator(self):
        class TempBoard(BoardScraper):
            board_name = "temp"
            base_url = "https://temp.com"

            def search(self, query, location=""):
                return []

            def get_detail(self, url):
                return RawOffer(source_url=url, board="temp")

        registered = register_board(TempBoard)
        assert registered is TempBoard
        assert BOARD_REGISTRY["temp"] is TempBoard
        BOARD_REGISTRY.pop("temp", None)

    def test_get_scraper_returns_instance(self):
        class TempBoard(BoardScraper):
            board_name = "temp"
            base_url = "https://temp.com"

            def search(self, query, location=""):
                return []

            def get_detail(self, url):
                return RawOffer(source_url=url, board="temp")

        register_board(TempBoard)
        scraper = get_scraper("temp")
        assert isinstance(scraper, TempBoard)
        BOARD_REGISTRY.pop("temp", None)

    def test_get_scraper_raises_on_unknown(self):
        with pytest.raises(KeyError, match="unknown"):
            get_scraper("unknown")
