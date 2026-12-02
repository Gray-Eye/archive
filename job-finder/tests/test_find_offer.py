from pathlib import Path
from unittest.mock import patch

import pytest
import sqlalchemy as sa

from src.boards.base import BoardScraper, RawOffer
from src.find_offer import scan_all_boards


@pytest.fixture
def db_path(tmp_path: Path) -> str:
    return str(tmp_path / "test.db")


class MockScraperA(BoardScraper):
    board_name = "board_a"
    base_url = "https://a.example.com"

    def search(self, query, location=""):
        return [
            RawOffer(source_url="https://a.example.com/job/1", board="board_a", raw_text="Job 1"),
            RawOffer(source_url="https://a.example.com/job/2", board="board_a", raw_text="Job 2"),
        ]

    def get_detail(self, url):
        return RawOffer(source_url=url, board="board_a")


class MockScraperB(BoardScraper):
    board_name = "board_b"
    base_url = "https://b.example.com"

    def search(self, query, location=""):
        return [
            RawOffer(source_url="https://b.example.com/job/1", board="board_b", raw_text="Job B"),
        ]

    def get_detail(self, url):
        return RawOffer(source_url=url, board="board_b")


class MockScraperEmpty(BoardScraper):
    board_name = "empty_board"
    base_url = "https://empty.example.com"

    def search(self, query, location=""):
        return []

    def get_detail(self, url):
        return RawOffer(source_url=url, board="empty_board")


@pytest.fixture
def mock_registry():
    return {
        "board_a": MockScraperA,
        "board_b": MockScraperB,
    }


class TestScanAllBoards:
    def test_returns_total_count(self, mock_registry):
        with patch("src.find_offer.BOARD_REGISTRY", mock_registry):
            total = scan_all_boards(query="python", location="Berlin", db_path=":memory:")
            assert total == 3

    def test_inserts_into_database(self, db_path):
        registry = {"board_a": MockScraperA}
        with patch("src.find_offer.BOARD_REGISTRY", registry):
            scan_all_boards(query="python", location="", db_path=db_path)
            from src.db.connection import get_db

            with get_db(db_path) as conn:
                result = conn.execute(sa.text("SELECT COUNT(*) FROM raw_offers")).scalar()
                assert result == 2

    def test_handles_empty_boards(self):
        registry = {"empty": MockScraperEmpty}
        with patch("src.find_offer.BOARD_REGISTRY", registry):
            total = scan_all_boards(query="python", location="", db_path=":memory:")
            assert total == 0

    def test_handles_duplicate_urls(self, db_path):
        class DupScraper(BoardScraper):
            board_name = "dup"
            base_url = "https://dup.com"

            def search(self, query, location=""):
                return [
                    RawOffer(source_url="https://dup.com/job/1", board="dup", raw_text="Same"),
                    RawOffer(source_url="https://dup.com/job/1", board="dup", raw_text="Same"),
                ]

            def get_detail(self, url):
                return RawOffer(source_url=url, board="dup")

        registry = {"dup": DupScraper}
        with patch("src.find_offer.BOARD_REGISTRY", registry):
            total = scan_all_boards(query="python", location="", db_path=db_path)
            assert total == 1

            from src.db.connection import get_db
            with get_db(db_path) as conn:
                count = conn.execute(sa.text("SELECT COUNT(*) FROM raw_offers")).scalar()
                assert count == 1

    def test_db_rows_have_correct_fields(self, db_path):
        registry = {"board_a": MockScraperA}
        with patch("src.find_offer.BOARD_REGISTRY", registry):
            scan_all_boards(query="python", location="", db_path=db_path)
            from src.db.connection import get_db

            with get_db(db_path) as conn:
                row = conn.execute(
                    sa.text("SELECT source_url, board, raw_text, status FROM raw_offers LIMIT 1")
                ).fetchone()
                assert row.source_url == "https://a.example.com/job/1"
                assert row.board == "board_a"
                assert row.raw_text == "Job 1"
                assert row.status == "pending"
