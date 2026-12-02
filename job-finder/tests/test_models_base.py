import httpx
import pytest

from src.models.base import ModelUnavailableError, OllamaClient


class TestOllamaPing:
    def test_ping_returns_true_on_success(self, monkeypatch):
        def mock_get(url, **kwargs):
            assert url == "http://localhost:11434/"
            return httpx.Response(200)

        monkeypatch.setattr(httpx, "get", mock_get)
        assert OllamaClient().ping()

    def test_ping_returns_false_on_connection_error(self, monkeypatch):
        def mock_get(url, **kwargs):
            raise httpx.ConnectError("Connection refused")

        monkeypatch.setattr(httpx, "get", mock_get)
        assert not OllamaClient().ping()

    def test_ping_returns_false_on_timeout(self, monkeypatch):
        def mock_get(url, **kwargs):
            raise httpx.TimeoutException("Timed out")

        monkeypatch.setattr(httpx, "get", mock_get)
        assert not OllamaClient().ping()

    def test_ping_custom_base_url(self, monkeypatch):
        captured = None
        def mock_get(url, **kwargs):
            nonlocal captured
            captured = url
            return httpx.Response(200)
        monkeypatch.setattr(httpx, "get", mock_get)
        client = OllamaClient(base_url="http://custom:8080")
        client.ping()
        assert captured == "http://custom:8080/"


class TestOllamaGenerate:
    def test_generate_returns_response_text(self, monkeypatch):
        def mock_post(url, **kwargs):
            assert url == "http://localhost:11434/api/generate"
            assert kwargs["json"]["model"] == "phi3"
            assert kwargs["json"]["prompt"] == "Hello"
            return httpx.Response(200, json={"response": "World"})

        monkeypatch.setattr(httpx, "post", mock_post)
        result = OllamaClient().generate(prompt="Hello", model="phi3")
        assert result == "World"

    def test_generate_uses_default_model(self, monkeypatch):
        captured = None
        def mock_post(url, **kwargs):
            nonlocal captured
            captured = kwargs["json"]["model"]
            return httpx.Response(200, json={"response": ""})
        monkeypatch.setattr(httpx, "post", mock_post)
        OllamaClient().generate(prompt="test")
        assert captured == "gemma3:4b"

    def test_generate_raises_on_http_error(self, monkeypatch):
        def mock_post(url, **kwargs):
            return httpx.Response(500, text="Internal Error")
        monkeypatch.setattr(httpx, "post", mock_post)
        with pytest.raises(ModelUnavailableError, match="500"):
            OllamaClient().generate(prompt="test", model="phi3")

    def test_generate_retries_on_timeout(self, monkeypatch):
        call_count = 0
        def mock_post(url, **kwargs):
            nonlocal call_count
            call_count += 1
            if call_count < 3:
                raise httpx.TimeoutException("Timed out")
            return httpx.Response(200, json={"response": "OK"})
        monkeypatch.setattr(httpx, "post", mock_post)
        result = OllamaClient().generate(prompt="test", model="phi3")
        assert result == "OK"
        assert call_count == 3

    def test_generate_raises_after_max_retries(self, monkeypatch):
        def mock_post(url, **kwargs):
            raise httpx.TimeoutException("Always times out")
        monkeypatch.setattr(httpx, "post", mock_post)
        with pytest.raises(httpx.TimeoutException):
            OllamaClient().generate(prompt="test", model="phi3")


class TestOllamaEmbed:
    def test_embed_returns_vector(self, monkeypatch):
        def mock_post(url, **kwargs):
            assert url == "http://localhost:11434/api/embeddings"
            assert kwargs["json"]["model"] == "phi3"
            assert kwargs["json"]["prompt"] == "Hello"
            return httpx.Response(200, json={"embedding": [0.1, 0.2, 0.3]})
        monkeypatch.setattr(httpx, "post", mock_post)
        result = OllamaClient().embed(text="Hello", model="phi3")
        assert result == [0.1, 0.2, 0.3]

    def test_embed_returns_empty_on_missing_key(self, monkeypatch):
        def mock_post(url, **kwargs):
            return httpx.Response(200, json={})
        monkeypatch.setattr(httpx, "post", mock_post)
        result = OllamaClient().embed(text="Hello", model="phi3")
        assert result == []

    def test_embed_raises_on_http_error(self, monkeypatch):
        def mock_post(url, **kwargs):
            return httpx.Response(400, text="Bad request")
        monkeypatch.setattr(httpx, "post", mock_post)
        with pytest.raises(ModelUnavailableError):
            OllamaClient().embed(text="test", model="phi3")
