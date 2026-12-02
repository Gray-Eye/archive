from dataclasses import dataclass
from pathlib import Path

import numpy as np
import sqlalchemy as sa

from src.db.connection import get_db, init_db
from src.db.schema import blob_to_embed, embed_to_blob, offers, raw_offers
from src.models.embeddings import FAISSIndex


@dataclass
class SearchResult:
    id: int
    title: str | None
    company: str | None
    location: str | None
    score: float
    source_url: str


def _get_unembedded_raw_ids(connection) -> list[tuple[int, str]]:
    join = raw_offers.outerjoin(offers, raw_offers.c.id == offers.c.raw_id)
    stmt = (
        sa.select(raw_offers.c.id, raw_offers.c.raw_text)
        .select_from(join)
        .where(offers.c.id.is_(None))
        .where(raw_offers.c.raw_text.isnot(None))
    )
    rows = connection.execute(stmt).fetchall()
    return [(row.id, row.raw_text) for row in rows]


def build_index(
    db_path: str | Path,
    index_path: str | Path,
    embedder,
    dim: int = 384,
) -> int:
    engine = init_db(db_path)
    faiss_index = FAISSIndex(dim=dim)
    count = 0
    with engine.begin() as conn:
        unembedded = _get_unembedded_raw_ids(conn)
        if not unembedded:
            return 0
        for raw_id, raw_text in unembedded:
            vector = embedder.encode(raw_text).astype(np.float32)
            stmt = (
                sa.insert(offers)
                .values(raw_id=raw_id, embedding=embed_to_blob(vector))
            )
            result = conn.execute(stmt)
            offer_id = result.inserted_primary_key[0]
            faiss_index.add(vector, offer_id)
            count += 1
    if count > 0:
        index_path = Path(index_path)
        faiss_index.save(index_path)
    return count


def search_offers(
    query: str,
    db_path: str | Path,
    index_path: str | Path,
    embedder,
    k: int = 20,
    dim: int = 384,
) -> list[SearchResult]:
    index_path = Path(index_path)
    if not index_path.exists():
        count = build_index(db_path=db_path, index_path=index_path, embedder=embedder, dim=dim)
        if count == 0:
            return []
    faiss_index = FAISSIndex(dim=dim)
    faiss_index.load(index_path)
    query_vector = embedder.encode(query).astype(np.float32)
    results = faiss_index.search(query_vector, k=k)
    if not results:
        return []
    offer_ids = [r[0] for r in results]
    engine = init_db(db_path)
    with engine.begin() as conn:
        stmt = (
            sa.select(
                offers.c.id,
                offers.c.title,
                offers.c.company,
                offers.c.location,
                raw_offers.c.source_url,
            )
            .select_from(offers.join(raw_offers, offers.c.raw_id == raw_offers.c.id))
            .where(offers.c.id.in_(offer_ids))
        )
        rows = conn.execute(stmt).fetchall()
        id_map = {row.id: row for row in rows}
    output = []
    for offer_id, distance in results:
        row = id_map.get(offer_id)
        if row is None:
            continue
        output.append(SearchResult(
            id=row.id,
            title=row.title,
            company=row.company,
            location=row.location,
            score=distance,
            source_url=row.source_url,
        ))
    return output
