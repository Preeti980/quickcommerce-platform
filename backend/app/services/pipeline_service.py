"""Scrape -> match -> store. Used by the scheduler, the admin refresh endpoint and on-demand search."""
import logging
from decimal import ROUND_HALF_UP, Decimal
from typing import Optional

from sqlalchemy.orm import Session

from app.repositories import catalog as repo
from app.scrapers import matcher
from app.scrapers.base import BaseScraper, ScraperError
from app.scrapers.registry import get_scrapers
from app.models.catalog import ProductPrice

log = logging.getLogger(__name__)


def _discount(price: Decimal, mrp: Optional[Decimal]) -> Optional[Decimal]:
    if not mrp or mrp <= 0 or price > mrp:
        return Decimal("0.00") if mrp else None
    return ((mrp - price) / mrp * 100).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def run_scrapers(db: Session, scrapers: list[BaseScraper], query: str) -> dict:
    stats = {"platforms_ok": 0, "prices_saved": 0, "errors": []}
    for scraper in scrapers:
        try:
            items = scraper.search(query)
        except ScraperError as exc:  # one platform failing must not stop the others
            log.warning("scrape failed: %s", exc)
            stats["errors"].append(str(exc))
            continue
        platform = repo.get_or_create_platform(db, scraper.platform)
        for raw in items:
            product = matcher.resolve_product(db, raw)
            db.add(
                ProductPrice(
                    product_id=product.id,
                    platform_id=platform.id,
                    price=raw.price,
                    mrp=raw.mrp,
                    discount_pct=_discount(raw.price, raw.mrp),
                    in_stock=raw.in_stock,
                    delivery_minutes=raw.delivery_minutes,
                )
            )
            stats["prices_saved"] += 1
        stats["platforms_ok"] += 1
    db.commit()
    return stats


def refresh_for_query(db: Session, query: str) -> dict:
    return run_scrapers(db, get_scrapers(), query)
