from pathlib import Path

import sqlalchemy as sa

from src.db.connection import init_db
from src.db.schema import offers, raw_offers
from src.models.extractor import extract_job_posting


def _get_unprocessed_offers(connection):
    join = offers.join(raw_offers, offers.c.raw_id == raw_offers.c.id)
    stmt = (
        sa.select(offers.c.id, raw_offers.c.raw_text)
        .select_from(join)
        .where(offers.c.title.is_(None))
        .where(raw_offers.c.raw_text.isnot(None))
    )
    return connection.execute(stmt).fetchall()


def extract_offers(
    db_path: str | Path,
    client,
    model: str = "phi3",
) -> int:
    engine = init_db(db_path)
    count = 0
    with engine.begin() as conn:
        rows = _get_unprocessed_offers(conn)
        for row in rows:
            result = extract_job_posting(text=row.raw_text, client=client, model=model)
            conn.execute(
                offers.update()
                .where(offers.c.id == row.id)
                .values(
                    title=result.title or None,
                    company=result.company or None,
                    location=result.location or None,
                    salary_min=int(result.salary_min) if result.salary_min else None,
                    salary_max=int(result.salary_max) if result.salary_max else None,
                    skills=result.required_skills or None,
                    seniority=result.seniority or None,
                    employment_type=result.employment_type or None,
                )
            )
            count += 1
    return count
