from pathlib import Path

import sqlalchemy as sa

from src.boards import BOARD_REGISTRY
from src.boards.base import RawOffer
from src.db.connection import get_db, init_db
from src.db.schema import raw_offers


def store_offer(offer: RawOffer, connection) -> None:
    stmt = sa.insert(raw_offers).values(
        source_url=offer.source_url,
        board=offer.board,
        raw_html=offer.raw_html,
        raw_text=offer.raw_text,
        status="pending",
    )
    connection.execute(stmt)


def scan_all_boards(
    query: str,
    location: str = "",
    db_path: str | Path | None = None,
) -> int:
    engine = init_db(db_path)
    total = 0
    for name, scraper_cls in BOARD_REGISTRY.items():
        scraper = scraper_cls()
        print(f"[{name}] Searching for '{query}' in '{location}'...")
        offers = scraper.search(query=query, location=location)
        with engine.begin() as conn:
            for offer in offers:
                try:
                    store_offer(offer, conn)
                    total += 1
                except sa.exc.IntegrityError:
                    print(f"  Skipping duplicate: {offer.source_url}")
    return total
