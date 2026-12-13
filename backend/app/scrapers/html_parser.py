"""BeautifulSoup helper for permitted, server-rendered pages (e.g. a partner's catalogue page
or your own saved HTML). Selectors are configuration, not code, so one parser serves many sites.
For JavaScript-rendered pages where automation is permitted, fetch the rendered HTML with
Playwright (page.content()) and pass it to the same function."""
from decimal import Decimal
from typing import Optional

from bs4 import BeautifulSoup

from app.scrapers.base import RawProduct
from app.scrapers.http_json import to_decimal

DEFAULT_SELECTORS = {
    "card": ".product-card",
    "name": ".product-name",
    "price": ".product-price",
    "mrp": ".product-mrp",
    "image": "img",
    "stock": ".out-of-stock",  # present => out of stock
}


def parse_product_cards(html: str, platform: str, selectors: Optional[dict] = None) -> list[RawProduct]:
    sel = {**DEFAULT_SELECTORS, **(selectors or {})}
    soup = BeautifulSoup(html, "html.parser")
    products: list[RawProduct] = []
    for card in soup.select(sel["card"]):
        name_el, price_el = card.select_one(sel["name"]), card.select_one(sel["price"])
        price = to_decimal(price_el.get_text(strip=True)) if price_el else None
        if not name_el or price is None:
            continue
        mrp_el, img_el = card.select_one(sel["mrp"]), card.select_one(sel["image"])
        products.append(
            RawProduct(
                platform=platform,
                name=name_el.get_text(strip=True),
                price=price,
                mrp=to_decimal(mrp_el.get_text(strip=True)) if mrp_el else None,
                image_url=img_el.get("src") if img_el else None,
                in_stock=card.select_one(sel["stock"]) is None,
            )
        )
    return products
