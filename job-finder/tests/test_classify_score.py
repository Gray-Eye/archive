import sqlalchemy as sa
from pathlib import Path

import pytest

from src.db.connection import init_db
from src.db.schema import embed_to_blob, raw_offers, offers
import numpy as np


@pytest.fixture
def db_path(tmp_path: Path) -> str:
    return str(tmp_path / "test.db")


def seed_offers(db_path: str, raw_texts: list[str]):
    engine = init_db(db_path)
    dim = 384
    with engine.begin() as conn:
        for i, text in enumerate(raw_texts):
            conn.execute(
                sa.insert(raw_offers).values(
                    source_url=f"https://a.com/{i}",
                    board="indeed",
                    raw_text=text,
                    status="pending",
                )
            )
            vector = np.zeros(dim, dtype=np.float32)
            conn.execute(
                sa.insert(offers).values(
                    raw_id=i + 1,
                    embedding=embed_to_blob(vector),
                )
            )
    return db_path


class TestScoreOffers:
    def test_returns_count(self, db_path):
        seed_offers(db_path, ["Python developer role", "Java architect role"])
        from src.classify_score import score_offers
        count = score_offers(db_path=db_path, profile_text="Python developer")
        assert count == 2

    def test_sets_tfidf_score(self, db_path):
        seed_offers(db_path, ["Python developer role"])
        from src.classify_score import score_offers
        score_offers(db_path=db_path, profile_text="Python developer")
        engine = init_db(db_path)
        with engine.begin() as conn:
            row = conn.execute(sa.select(offers)).first()
            assert row.tfidf_score is not None
            assert row.score is not None

    def test_matching_offer_ranks_higher(self, db_path):
        seed_offers(db_path, [
            "Senior Java architect with Spring Boot experience",
            "Python developer with Django and ML skills",
        ])
        from src.classify_score import score_offers
        score_offers(db_path=db_path, profile_text="Python developer machine learning")
        engine = init_db(db_path)
        with engine.begin() as conn:
            rows = conn.execute(sa.select(offers).order_by(offers.c.score.desc())).fetchall()
            assert rows[0].id == 2

    def test_handles_empty_db(self, db_path):
        init_db(db_path)
        from src.classify_score import score_offers
        count = score_offers(db_path=db_path, profile_text="Python")
        assert count == 0

    def test_handles_empty_profile(self, db_path):
        seed_offers(db_path, ["Python developer role"])
        from src.classify_score import score_offers
        count = score_offers(db_path=db_path, profile_text="")
        assert count == 1

    def test_handles_single_offer(self, db_path):
        seed_offers(db_path, ["React frontend developer"])
        from src.classify_score import score_offers
        count = score_offers(db_path=db_path, profile_text="React developer")
        assert count == 1

    def test_handles_offers_without_raw_text(self, db_path):
        engine = init_db(db_path)
        with engine.begin() as conn:
            conn.execute(
                sa.insert(raw_offers).values(
                    source_url="https://a.com/0",
                    board="indeed",
                    raw_text=None,
                )
            )
            conn.execute(
                sa.insert(offers).values(raw_id=1, embedding=np.zeros(384, dtype=np.float32).tobytes())
            )
        from src.classify_score import score_offers
        count = score_offers(db_path=db_path, profile_text="Python")
        assert count == 0
