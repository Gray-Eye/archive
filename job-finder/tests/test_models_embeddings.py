from pathlib import Path

import numpy as np
import pytest


class TestFAISSIndex:
    def test_search_returns_empty_on_empty_index(self):
        from src.models.embeddings import FAISSIndex
        index = FAISSIndex(dim=384)
        results = index.search(np.zeros(384), k=5)
        assert results == []

    def test_size_returns_zero_on_new_index(self):
        from src.models.embeddings import FAISSIndex
        assert FAISSIndex(dim=384).size == 0

    def test_add_and_search(self):
        from src.models.embeddings import FAISSIndex
        index = FAISSIndex(dim=10)
        embedding = np.random.randn(10).astype(np.float32)
        index.add(embedding, offer_id=1)
        assert index.size == 1
        results = index.search(embedding, k=5)
        assert len(results) == 1
        assert results[0][0] == 1  # offer_id
        assert results[0][1] < 1e-4  # near-zero distance (same vector)

    def test_search_returns_closest_match(self):
        from src.models.embeddings import FAISSIndex
        index = FAISSIndex(dim=5)
        index.add(np.array([1.0, 0.0, 0.0, 0.0, 0.0], dtype=np.float32), offer_id=1)
        index.add(np.array([10.0, 0.0, 0.0, 0.0, 0.0], dtype=np.float32), offer_id=2)
        results = index.search(np.array([0.9, 0.0, 0.0, 0.0, 0.0], dtype=np.float32), k=2)
        assert results[0][0] == 1  # closest

    def test_search_returns_multiple_results(self):
        from src.models.embeddings import FAISSIndex
        index = FAISSIndex(dim=4)
        for i in range(10):
            index.add(np.random.randn(4).astype(np.float32), offer_id=i)
        results = index.search(np.random.randn(4).astype(np.float32), k=3)
        assert len(results) == 3

    def test_search_handles_1d_input(self):
        from src.models.embeddings import FAISSIndex
        index = FAISSIndex(dim=4)
        index.add(np.array([1.0, 0.0, 0.0, 0.0], dtype=np.float32), offer_id=1)
        results = index.search(np.array([1.0, 0.0, 0.0, 0.0], dtype=np.float32), k=5)
        assert len(results) == 1

    def test_save_and_load(self, tmp_path: Path):
        from src.models.embeddings import FAISSIndex
        index = FAISSIndex(dim=4)
        index.add(np.array([1.0, 0.0, 0.0, 0.0], dtype=np.float32), offer_id=42)
        path = tmp_path / "test.index"
        index.save(path)
        loaded = FAISSIndex(dim=4)
        loaded.load(path)
        assert loaded.size == 1
        results = loaded.search(np.array([1.0, 0.0, 0.0, 0.0], dtype=np.float32), k=5)
        assert len(results) == 1
        assert results[0][0] == 42

    def test_load_raises_on_missing_file(self):
        from src.models.embeddings import FAISSIndex
        with pytest.raises(FileNotFoundError):
            FAISSIndex(dim=4).load("/nonexistent/path.index")


class TestMiniLMEmbedder:
    def test_encode_returns_vector(self):
        from src.models.embeddings import MiniLMEmbedder
        embedder = MiniLMEmbedder(model_name="all-MiniLM-L6-v2")
        result = embedder.encode("Hello world")
        assert isinstance(result, np.ndarray)
        assert result.ndim == 1
        assert result.shape[0] > 0

    def test_encode_batch_returns_matrix(self):
        from src.models.embeddings import MiniLMEmbedder
        embedder = MiniLMEmbedder(model_name="all-MiniLM-L6-v2")
        result = embedder.encode_batch(["Hello", "World"])
        assert isinstance(result, np.ndarray)
        assert result.ndim == 2
        assert result.shape[0] == 2

    def test_uses_cached_model_if_available(self, tmp_path: Path):
        from src.models.embeddings import MiniLMEmbedder
        embedder = MiniLMEmbedder(model_name="all-MiniLM-L6-v2", cache_dir=tmp_path)
        assert embedder.cache_dir == tmp_path
        assert embedder._model is None

    def test_model_lazy_loaded(self):
        from src.models.embeddings import MiniLMEmbedder
        embedder = MiniLMEmbedder()
        assert embedder._model is None
        embedder.encode("test")
        assert embedder._model is not None
