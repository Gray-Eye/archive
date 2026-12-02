import sqlalchemy as sa
from pathlib import Path

import numpy as np
import pytest

from src.db.connection import init_db
from src.db.schema import raw_offers, offers


class StubEmbedder:
    def __init__(self, dim: int = 384):
        self.dim = dim
        self.calls: list[str] = []

    def encode(self, text: str) -> np.ndarray:
        self.calls.append(text)
        return np.zeros(self.dim, dtype=np.float32)

    def encode_batch(self, texts: list[str]) -> np.ndarray:
        self.calls.extend(texts)
        return np.zeros((len(texts), self.dim), dtype=np.float32)


@pytest.fixture
def db_path(tmp_path: Path) -> str:
    return str(tmp_path / "test.db")


@pytest.fixture
def index_path(tmp_path: Path) -> Path:
    return tmp_path / "offers.index"


@pytest.fixture
def seeded_db(db_path: str):
    engine = init_db(db_path)
    with engine.begin() as conn:
        conn.execute(
            sa.insert(raw_offers).values(
                [
                    {"source_url": "https://a.com/1", "board": "indeed", "raw_text": "Python developer needed for web app", "status": "pending"},
                    {"source_url": "https://a.com/2", "board": "indeed", "raw_text": "Senior Java architect position", "status": "pending"},
                    {"source_url": "https://a.com/3", "board": "indeed", "raw_text": "Data scientist with ML experience", "status": "pending"},
                ]
            )
        )
    return db_path


@pytest.fixture
def seeded_with_nulls(db_path: str):
    engine = init_db(db_path)
    with engine.begin() as conn:
        conn.execute(
            sa.insert(raw_offers).values(
                [
                    {"source_url": "https://a.com/1", "board": "indeed", "raw_text": "Has text", "status": "pending"},
                    {"source_url": "https://a.com/2", "board": "indeed", "raw_text": None, "status": "pending"},
                    {"source_url": "https://a.com/3", "board": "indeed", "raw_text": None, "status": "pending"},
                ]
            )
        )
    return db_path


@pytest.fixture
def seeded_partial(db_path: str):
    engine = init_db(db_path)
    with engine.begin() as conn:
        conn.execute(
            sa.insert(raw_offers).values(
                [
                    {"source_url": "https://a.com/1", "board": "indeed", "raw_text": "First offer", "status": "pending"},
                    {"source_url": "https://a.com/2", "board": "indeed", "raw_text": "Second offer", "status": "pending"},
                ]
            )
        )
        conn.execute(
            sa.insert(offers).values(
                {"raw_id": 1, "title": "First", "embedding": np.zeros(384, dtype=np.float32).tobytes()}
            )
        )
    return db_path


class TestBuildIndex:
    def test_creates_offers_rows(self, seeded_db, index_path):
        from src.search import build_index
        embedder = StubEmbedder()
        count = build_index(db_path=seeded_db, index_path=index_path, embedder=embedder)
        assert count == 3
        engine = init_db(seeded_db)
        with engine.begin() as conn:
            rows = conn.execute(sa.select(offers)).fetchall()
            assert len(rows) == 3
            for row in rows:
                assert row.raw_id is not None
                assert row.embedding is not None

    def test_returns_count(self, seeded_db, index_path):
        from src.search import build_index
        embedder = StubEmbedder()
        count = build_index(db_path=seeded_db, index_path=index_path, embedder=embedder)
        assert count == 3

    def test_handles_empty_db(self, db_path, index_path):
        from src.search import build_index
        init_db(db_path)
        embedder = StubEmbedder()
        count = build_index(db_path=db_path, index_path=index_path, embedder=embedder)
        assert count == 0

    def test_skips_null_raw_text(self, seeded_with_nulls, index_path):
        from src.search import build_index
        embedder = StubEmbedder()
        count = build_index(db_path=seeded_with_nulls, index_path=index_path, embedder=embedder)
        assert count == 1

    def test_embeds_using_raw_text(self, seeded_db, index_path):
        from src.search import build_index
        embedder = StubEmbedder()
        build_index(db_path=seeded_db, index_path=index_path, embedder=embedder)
        assert len(embedder.calls) == 3
        assert "Python developer" in embedder.calls[0]

    def test_skips_already_embedded(self, seeded_partial, index_path):
        from src.search import build_index
        embedder = StubEmbedder()
        count = build_index(db_path=seeded_partial, index_path=index_path, embedder=embedder)
        assert count == 1

    def test_saves_faiss_index(self, seeded_db, index_path):
        from src.search import build_index
        embedder = StubEmbedder()
        build_index(db_path=seeded_db, index_path=index_path, embedder=embedder)
        assert index_path.exists()

    def test_index_size_matches_embedded_count(self, seeded_db, index_path):
        from src.search import build_index
        from src.models.embeddings import FAISSIndex
        embedder = StubEmbedder()
        build_index(db_path=seeded_db, index_path=index_path, embedder=embedder)
        loaded = FAISSIndex(dim=embedder.dim)
        loaded.load(index_path)
        assert loaded.size == 3


class TestSearchOffers:
    def test_returns_search_results(self, seeded_db, index_path):
        from src.search import build_index, search_offers
        embedder = StubEmbedder()
        build_index(db_path=seeded_db, index_path=index_path, embedder=embedder)
        results = search_offers(query="python", db_path=seeded_db, index_path=index_path, embedder=embedder, k=5)
        assert len(results) > 0
        for r in results:
            assert r.title is None or isinstance(r.title, str)
            assert r.score is not None

    def test_limits_results_to_k(self, seeded_db, index_path):
        from src.search import build_index, search_offers
        embedder = StubEmbedder()
        build_index(db_path=seeded_db, index_path=index_path, embedder=embedder)
        results = search_offers(query="test", db_path=seeded_db, index_path=index_path, embedder=embedder, k=2)
        assert len(results) == 2

    def test_returns_empty_when_no_index(self, db_path, index_path):
        from src.search import search_offers
        init_db(db_path)
        embedder = StubEmbedder()
        results = search_offers(query="python", db_path=db_path, index_path=index_path, embedder=embedder, k=5)
        assert results == []

    def test_builds_index_if_not_exists(self, seeded_db, index_path):
        from src.search import search_offers
        embedder = StubEmbedder()
        results = search_offers(query="python", db_path=seeded_db, index_path=index_path, embedder=embedder, k=5)
        assert len(results) > 0
        assert index_path.exists()

    def test_result_contains_source_url(self, seeded_db, index_path):
        from src.search import build_index, search_offers
        embedder = StubEmbedder()
        build_index(db_path=seeded_db, index_path=index_path, embedder=embedder)
        results = search_offers(query="python", db_path=seeded_db, index_path=index_path, embedder=embedder, k=5)
        assert len(results) >= 1
        assert "https://a.com/" in results[0].source_url
