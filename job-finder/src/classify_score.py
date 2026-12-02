from pathlib import Path

import sqlalchemy as sa

from src.db.connection import init_db
from src.db.schema import offers, raw_offers


def score_offers(
    db_path: str | Path,
    profile_text: str,
) -> int:
    engine = init_db(db_path)
    with engine.begin() as conn:
        join = offers.join(raw_offers, offers.c.raw_id == raw_offers.c.id)
        rows = conn.execute(
            sa.select(offers.c.id, raw_offers.c.raw_text)
            .select_from(join)
            .where(raw_offers.c.raw_text.isnot(None))
        ).fetchall()
        if not rows:
            return 0
        texts = [row.raw_text for row in rows]
        ids = [row.id for row in rows]
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.metrics.pairwise import cosine_similarity
    vectorizer = TfidfVectorizer(stop_words="english")
    tfidf_matrix = vectorizer.fit_transform(texts + [profile_text])
    profile_vector = tfidf_matrix[-1:]
    offer_vectors = tfidf_matrix[:-1]
    similarities = cosine_similarity(offer_vectors, profile_vector).flatten()
    with engine.begin() as conn:
        for offer_id, score in zip(ids, similarities):
            conn.execute(
                offers.update()
                .where(offers.c.id == offer_id)
                .values(tfidf_score=float(score), score=float(score))
            )
    return len(ids)
