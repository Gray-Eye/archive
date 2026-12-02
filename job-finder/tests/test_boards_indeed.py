import time
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest
import requests

from src.boards.indeed import Indeed

FIXTURES = Path(__file__).parent / "fixtures" / "indeed"


def _read_fixture(name: str) -> str:
    return (FIXTURES / name).read_text(encoding="utf-8")


class TestIndeedSearch:
    def test_empty_results(self):
        scraper = Indeed()
        with patch.object(requests, "get") as mock_get:
            mock_get.return_value = MagicMock(
                ok=True, status_code=200, text=_read_fixture("empty.html")
            )
            results = scraper.search(query="xyznonexistent123", location="")
            assert len(results) == 0

    def test_single_result(self):
        scraper = Indeed()
        with patch.object(requests, "get") as mock_get:
            mock_get.return_value = MagicMock(
                ok=True, status_code=200, text=_read_fixture("single.html")
            )
            results = scraper.search(query="software engineer", location="San Francisco", max_pages=1)
            assert len(results) == 1
            offer = results[0]
            assert "abc123" in offer.source_url
            assert "Software Engineer" in offer.raw_text
            assert "TechCorp" in offer.raw_text
            assert "San Francisco" in offer.raw_text

    def test_paginated_results(self):
        scraper = Indeed()
        with patch.object(requests, "get") as mock_get:
            mock_get.return_value = MagicMock(
                ok=True, status_code=200, text=_read_fixture("paginated.html")
            )
            results = scraper.search(query="developer", location="", max_pages=1)
            assert len(results) == 2
            titles_in_text = [
                "Frontend Developer" in o.raw_text for o in results
            ]
            assert any(titles_in_text)

    def test_search_url_construction(self):
        scraper = Indeed()
        captured = []

        def mock_get(url, **kwargs):
            captured.append((url, kwargs.get("params", {})))
            return MagicMock(
                ok=True, status_code=200, text=_read_fixture("single.html")
            )

        with patch.object(requests, "get", side_effect=mock_get):
            scraper.search(query="python", location="Berlin", max_pages=2)
            assert len(captured) == 2
            params_0 = captured[0][1]
            assert params_0["q"] == "python"
            assert params_0["l"] == "Berlin"
            assert params_0["start"] == 0
            params_1 = captured[1][1]
            assert params_1["start"] == 10

    def test_polite_delay(self):
        scraper = Indeed()
        timings = []

        def mock_get(url, **kwargs):
            timings.append(time.time())
            return MagicMock(
                ok=True, status_code=200, text=_read_fixture("single.html")
            )

        with patch.object(requests, "get", side_effect=mock_get):
            scraper.search(query="test", location="", max_pages=3)
            assert len(timings) == 3
            if len(timings) > 1:
                gaps = [timings[i + 1] - timings[i] for i in range(len(timings) - 1)]
                for gap in gaps:
                    assert 2.0 <= gap <= 6.0, f"Delay {gap:.2f}s out of 2-6s range"

    def test_robots_txt_respected(self):
        scraper = Indeed()
        assert scraper.robots_check("https://www.indeed.com/jobs?q=test") is True

    def test_http_error_raises(self):
        scraper = Indeed()
        with patch.object(requests, "get") as mock_get:
            mock_get.return_value = MagicMock(ok=False, status_code=403)
            with pytest.raises(ConnectionError, match="Indeed returned 403"):
                scraper.search(query="test", location="", max_pages=1)


class TestIndeedGetDetail:
    def test_detail_parsing(self):
        scraper = Indeed()
        with patch.object(requests, "get") as mock_get:
            mock_get.return_value = MagicMock(
                ok=True, status_code=200, text=_read_fixture("detail.html")
            )
            offer = scraper.get_detail("https://www.indeed.com/viewjob?jk=abc123")
            assert "Senior Software Engineer" in offer.raw_text
            assert "TechCorp Inc." in offer.raw_text
            assert "5+ years Python" in offer.raw_text
