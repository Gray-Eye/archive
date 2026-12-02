from pathlib import Path

import sqlalchemy as sa

from src.db.connection import init_db
from src.db.schema import applied, offers, raw_offers


def generate_report(db_path: str | Path) -> str:
    engine = init_db(db_path)
    with engine.begin() as conn:
        join = applied.join(offers, applied.c.offer_id == offers.c.id).join(
            raw_offers, offers.c.raw_id == raw_offers.c.id
        )
        rows = conn.execute(
            sa.select(
                applied.c.id,
                offers.c.title,
                offers.c.company,
                offers.c.score,
                applied.c.status,
                applied.c.applied_at,
                raw_offers.c.source_url,
            )
            .select_from(join)
            .order_by(applied.c.id)
        ).fetchall()
    if not rows:
        return "No applications prepared yet."
    lines = ["# HITL Application Report", f"Total: {len(rows)}", ""]
    for row in rows:
        lines.append(f"## {row.title or 'Unknown'} at {row.company or 'Unknown'}")
        lines.append(f"  Status: {row.status}")
        lines.append(f"  Score: {row.score or 0.0:.2f}")
        lines.append(f"  URL: {row.source_url}")
        lines.append("")
    return "\n".join(lines)
