import sqlalchemy as sa
import numpy as np
from pathlib import Path

import pytest

from src.db.connection import init_db
from src.db.schema import embed_to_blob, raw_offers, offers


class MockClient:
    def __init__(self, response_json: str = ""):
        self.response_json = response_json
        self.calls: list[dict] = []

    def generate(self, prompt: str, model: str = "", temperature: float = 0.3, max_tokens: int = 1024):
        self.calls.append({"prompt": prompt, "model": model, "temperature": temperature})
        import json
        return json.dumps(self.response_json) if isinstance(self.response_json, dict) else self.response_json


SAMPLE_EXTRACTED = {
    "title": "Senior Python Developer",
    "company": "TechCorp",
    "location": "Berlin, Germany",
    "salary_min": 80000,
    "salary_max": 120000,
    "required_skills": ["Python", "Django", "PostgreSQL"],
    "seniority": "senior",
    "employment_type": "full-time",
}


@pytest.fixture
def db_path(tmp_path: Path) -> str:
    return str(tmp_path / "test.db")


def seed_two_offers(db_path: str, raw_texts: list[str] | None = None):
    if raw_texts is None:
        raw_texts = ["Senior Python developer at TechCorp in Berlin", "Junior JS dev"]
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
    return engine


class TestExtractOffers:
    def test_extracts_and_updates_offers(self, db_path):
        from src.processing import extract_offers
        seed_two_offers(db_path)
        mock = MockClient(response_json=SAMPLE_EXTRACTED)
        count = extract_offers(db_path=db_path, client=mock)
        assert count == 2
        engine = init_db(db_path)
        with engine.begin() as conn:
            rows = conn.execute(sa.select(offers)).fetchall()
            for row in rows:
                assert row.title == "Senior Python Developer"
                assert row.company == "TechCorp"

    def test_returns_count(self, db_path):
        from src.processing import extract_offers
        seed_two_offers(db_path)
        mock = MockClient(response_json=SAMPLE_EXTRACTED)
        count = extract_offers(db_path=db_path, client=mock)
        assert count == 2

    def test_handles_empty_db(self, db_path):
        from src.processing import extract_offers
        init_db(db_path)
        mock = MockClient(response_json=SAMPLE_EXTRACTED)
        count = extract_offers(db_path=db_path, client=mock)
        assert count == 0

    def test_skips_already_extracted(self, db_path):
        from src.processing import extract_offers
        seed_two_offers(db_path)
        engine = init_db(db_path)
        with engine.begin() as conn:
            conn.execute(
                offers.update().where(offers.c.id == 1).values(title="Already Done")
            )
        mock = MockClient(response_json=SAMPLE_EXTRACTED)
        count = extract_offers(db_path=db_path, client=mock)
        assert count == 1

    def test_handles_extraction_failure(self, db_path):
        from src.processing import extract_offers
        seed_two_offers(db_path)
        mock = MockClient(response_json="not valid json")
        count = extract_offers(db_path=db_path, client=mock)
        assert count == 2
        engine = init_db(db_path)
        with engine.begin() as conn:
            rows = conn.execute(sa.select(offers)).fetchall()
            for row in rows:
                assert row.title is None

    def test_updates_correct_fields(self, db_path):
        from src.processing import extract_offers
        seed_two_offers(db_path, raw_texts=["Python role at TechCorp"])
        mock = MockClient(response_json=SAMPLE_EXTRACTED)
        extract_offers(db_path=db_path, client=mock)
        engine = init_db(db_path)
        with engine.begin() as conn:
            row = conn.execute(sa.select(offers)).first()
            assert row.title == "Senior Python Developer"
            assert row.company == "TechCorp"
            assert row.location == "Berlin, Germany"
            assert row.salary_min == 80000
            assert row.salary_max == 120000
            assert row.seniority == "senior"
            assert row.employment_type == "full-time"

    def test_passes_correct_text_to_extractor(self, db_path):
        from src.processing import extract_offers
        seed_two_offers(db_path, raw_texts=["Custom text for testing"])
        mock = MockClient(response_json=SAMPLE_EXTRACTED)
        extract_offers(db_path=db_path, client=mock)
        assert len(mock.calls) == 1
        assert "Custom text for testing" in mock.calls[0]["prompt"]
