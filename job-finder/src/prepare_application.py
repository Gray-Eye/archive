from pathlib import Path

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import sqlalchemy as sa

from src.db.connection import init_db
from src.db.schema import offers, raw_offers, applied
from datetime import datetime


class PrivacyError(Exception):
    def __init__(self, destination: str):
        super().__init__(f"Refusing to send data to external destination: {destination}")


def render_template(template_path: Path, context: dict) -> str:
    content = template_path.read_text()
    for key, value in context.items():
        content = content.replace(f"{{{key}}}", str(value) if value else "")
    return content


def discover_templates(template_dir: Path) -> list[Path]:
    if not template_dir.exists():
        return []
    return sorted(template_dir.glob("*.md"))


def _load_cv_texts(cv_dir: Path) -> list[tuple[Path, str]]:
    results = []
    for path in sorted(cv_dir.glob("*.md")):
        results.append((path, path.read_text()))
    return results


def select_cv_variant(cv_dir: Path, offer_text: str) -> Path | None:
    cvs = _load_cv_texts(cv_dir)
    if not cvs:
        return None
    paths, texts = zip(*cvs)
    vectorizer = TfidfVectorizer(stop_words="english")
    tfidf_matrix = vectorizer.fit_transform(list(texts) + [offer_text])
    cv_vectors = tfidf_matrix[:-1]
    offer_vector = tfidf_matrix[-1:]
    similarities = cosine_similarity(cv_vectors, offer_vector).flatten()
    best_idx = int(similarities.argmax())
    return paths[best_idx]


def _get_offer_context(db_path: str | Path, offer_id: int) -> dict:
    engine = init_db(db_path)
    with engine.begin() as conn:
        join = offers.join(raw_offers, offers.c.raw_id == raw_offers.c.id)
        row = conn.execute(
            sa.select(
                offers.c.title,
                offers.c.company,
                offers.c.location,
                offers.c.score,
                raw_offers.c.raw_text,
                raw_offers.c.board,
            )
            .select_from(join)
            .where(offers.c.id == offer_id)
        ).first()
    if row is None:
        raise ValueError(f"Offer {offer_id} not found")
    return {
        "company": row.company or "",
        "role": row.title or "",
        "skills_highlight": "",
        "experience_relevant": "",
        "raw_text": row.raw_text or "",
        "score": row.score or 0.0,
        "board": row.board or "unknown",
    }


def prepare_application(
    db_path: str | Path,
    offer_id: int,
    template_path: Path,
    output_dir: Path,
    cv_dir: Path | None = None,
) -> dict | None:
    context = _get_offer_context(db_path, offer_id)
    engine = init_db(db_path)
    offer_board = context["board"]
    offer_output_dir = output_dir / offer_board / str(offer_id)
    offer_output_dir.mkdir(parents=True, exist_ok=True)
    cover_path = offer_output_dir / "cover_letter.md"
    rendered = render_template(template_path, context)
    cover_path.write_text(rendered)
    selected_cv = None
    if cv_dir:
        found = select_cv_variant(cv_dir, context["raw_text"])
        if found:
            selected_cv = str(found)
            dest = offer_output_dir / found.name
            dest.write_text(found.read_text())
    context["cv_path"] = selected_cv
    context["cover_letter_path"] = str(cover_path)
    with engine.begin() as conn:
        conn.execute(
            sa.insert(applied).values(
                offer_id=offer_id,
                cv_variant=selected_cv,
                cover_letter_path=str(cover_path),
                match_score=context["score"],
                status="pending",
                applied_at=datetime.now(),
            )
        )
    return context
