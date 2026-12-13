"""Builds the price-comparison view from the latest price snapshot per platform."""
import logging
from typing import Optional

from sqlalchemy.orm import Session

from app.repositories import catalog as repo
from app.schemas.catalog import CompareProductOut, PlatformPriceOut
from app.services import pipeline_service

log = logging.getLogger(__name__)

SORTS = {"price_asc", "price_desc", "discount_desc", "name"}


def compare(
    db: Session,
    *,
    q: Optional[str],
    sort: str = "price_asc",
    platform: Optional[str] = None,
    in_stock: Optional[bool] = None,
    min_price: Optional[float] = None,
    max_price: Optional[float] = None,
    live: bool = False,
) -> list[CompareProductOut]:
    products = repo.search_catalog_products(db, q)
    # Nothing known locally (or caller asked for fresh data) -> ask the platforms, then re-read.
    if q and (live or not products):
        try:
            pipeline_service.refresh_for_query(db, q)
            products = repo.search_catalog_products(db, q)
        except Exception:  # never let a scraper failure break search
            log.exception("live refresh failed for %r", q)

    prices_by_product = repo.latest_prices(db, [p.id for p in products])
    results: list[CompareProductOut] = []

    for product in products:
        rows = prices_by_product.get(product.id, [])
        if platform:
            rows = [r for r in rows if r.platform.name.lower() == platform.lower()]
        if in_stock is not None:
            rows = [r for r in rows if r.in_stock == in_stock]
        if min_price is not None:
            rows = [r for r in rows if float(r.price) >= min_price]
        if max_price is not None:
            rows = [r for r in rows if float(r.price) <= max_price]
        if not rows:
            continue

        available = [r for r in rows if r.in_stock] or []
        # cheapest wins; on a price tie the faster delivery wins (delivery time is part of the real price)
        lowest = min(available, key=lambda r: (r.price, r.delivery_minutes or 9999)) if available else None
        prices = [
            PlatformPriceOut(
                platform=r.platform.name,
                price=float(r.price),
                mrp=float(r.mrp) if r.mrp is not None else None,
                discount_pct=float(r.discount_pct) if r.discount_pct is not None else None,
                in_stock=r.in_stock,
                delivery_minutes=r.delivery_minutes,
                scraped_at=r.scraped_at,
                is_lowest=lowest is not None and r.id == lowest.id,
            )
            for r in sorted(rows, key=lambda r: (not r.in_stock, r.price))
        ]
        results.append(
            CompareProductOut(
                id=product.id,
                name=product.name,
                brand=product.brand,
                size=product.size,
                image_url=product.image_url,
                category=product.category.name if product.category else None,
                prices=prices,
                lowest_price=float(lowest.price) if lowest else None,
                lowest_platform=lowest.platform.name if lowest else None,
                last_updated=max(r.scraped_at for r in rows),
            )
        )

    inf = float("inf")
    if sort == "price_desc":
        results.sort(key=lambda p: -(p.lowest_price if p.lowest_price is not None else -inf))
    elif sort == "discount_desc":
        results.sort(key=lambda p: -max((x.discount_pct or 0) for x in p.prices))
    elif sort == "name":
        results.sort(key=lambda p: p.name.lower())
    else:  # price_asc; out-of-stock-only products go last
        results.sort(key=lambda p: p.lowest_price if p.lowest_price is not None else inf)
    return results
