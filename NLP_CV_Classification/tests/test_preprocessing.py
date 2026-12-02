import pytest

try:
    from src.nlp_pipeline.preprocessing import (
        clean_text_basic,
        extract_category_at_level,
    )
    HAS_NLP = True
except ImportError:
    HAS_NLP = False


@pytest.mark.skipif(not HAS_NLP, reason="NLP deps not installed")
class TestExtractCategoryAtLevel:
    def test_extracts_top_level(self):
        result = extract_category_at_level('["Food >> Beverages >> Wine"]', level=0)
        assert result == "Food"

    def test_extracts_nested_level(self):
        result = extract_category_at_level('["Food >> Beverages >> Wine"]', level=2)
        assert result == "Wine"

    def test_returns_unknown_on_invalid(self):
        result = extract_category_at_level("", level=0)
        assert result == "Unknown"


@pytest.mark.skipif(not HAS_NLP, reason="NLP deps not installed")
class TestCleanTextBasic:
    def test_lowercases(self):
        assert clean_text_basic("HELLO World") == "hello world"

    def test_removes_urls(self):
        result = clean_text_basic("check http://example.com")
        assert "http" not in result

    def test_removes_html(self):
        result = clean_text_basic("<p>hello</p>")
        assert result == "hello"

    def test_removes_punctuation_and_digits(self):
        result = clean_text_basic("hello! 123 world?")
        assert result == "hello world"

    def test_normalizes_whitespace(self):
        result = clean_text_basic("hello   world")
        assert result == "hello world"

    def test_handles_empty_string(self):
        assert clean_text_basic("") == ""

    def test_handles_numeric_input(self):
        result = clean_text_basic(12345)
        assert result == ""
