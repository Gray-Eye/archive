import json
from datetime import datetime

import numpy as np
from sqlalchemy import (
    JSON,
    BigInteger,
    Column,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    LargeBinary,
    MetaData,
    String,
    Table,
    Text,
    UniqueConstraint,
)

metadata = MetaData()

raw_offers = Table(
    "raw_offers",
    metadata,
    Column("id", Integer, primary_key=True, autoincrement=True),
    Column("source_url", String(2048), nullable=False),
    Column("board", String(128), nullable=False),
    Column("raw_html", Text, nullable=True),
    Column("raw_text", Text, nullable=True),
    Column("scraped_at", DateTime, default=datetime.utcnow),
    Column("status", String(32), default="pending"),
    UniqueConstraint("source_url", name="uq_raw_offers_source_url"),
)

offers = Table(
    "offers",
    metadata,
    Column("id", Integer, primary_key=True, autoincrement=True),
    Column("raw_id", Integer, ForeignKey("raw_offers.id", ondelete="CASCADE"), nullable=False),
    Column("title", String(512), nullable=True),
    Column("company", String(256), nullable=True),
    Column("location", String(256), nullable=True),
    Column("salary_min", BigInteger, nullable=True),
    Column("salary_max", BigInteger, nullable=True),
    Column("currency", String(8), default="EUR"),
    Column("description_clean", Text, nullable=True),
    Column("skills", JSON, nullable=True),
    Column("preferred_skills", JSON, nullable=True),
    Column("seniority", String(32), nullable=True),
    Column("employment_type", String(32), nullable=True),
    Column("embedding", LargeBinary, nullable=True),
    Column("features", JSON, nullable=True),
    Column("score", Float, nullable=True),
    Column("tfidf_score", Float, nullable=True),
    Column("created_at", DateTime, default=datetime.utcnow),
)

applied = Table(
    "applied",
    metadata,
    Column("id", Integer, primary_key=True, autoincrement=True),
    Column("offer_id", Integer, ForeignKey("offers.id", ondelete="CASCADE"), nullable=False),
    Column("cv_variant", String(256), nullable=True),
    Column("cover_letter_path", String(1024), nullable=True),
    Column("match_score", Float, nullable=True),
    Column("tfidf_score", Float, nullable=True),
    Column("applied_at", DateTime, nullable=True),
    Column("status", String(32), default="pending"),
    Column("outcome", String(256), nullable=True),
)


def embed_to_blob(vector: np.ndarray) -> bytes:
    return vector.astype(np.float32).tobytes()


def blob_to_embed(blob: bytes) -> np.ndarray:
    return np.frombuffer(blob, dtype=np.float32)


def skills_to_json(skills: list[str]) -> str:
    return json.dumps(skills)


def json_to_skills(value: str | list) -> list[str]:
    if isinstance(value, list):
        return value
    return json.loads(value) if value else []
