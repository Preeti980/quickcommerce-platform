"""Mock adapter used for development, tests and the demo.

Blinkit / Zepto prices are the sample test data from the assessment brief.
Every other row (BigBasket column, extra products, MRP, delivery times, images)
is illustrative mock data only.
"""
from decimal import Decimal
from typing import Optional

from app.scrapers.base import BaseScraper, RawProduct

# name -> category, mrp, image, {platform: (price, in_stock, delivery_minutes)}
MOCK_CATALOG: list[dict] = [
    {
        "name": "Amul Milk 500ml", "category": "Dairy", "mrp": 35,
        "prices": {"Blinkit": (34, True, 10), "Zepto": (32, True, 8), "BigBasket": (33, True, 45)},
    },
    {
        "name": "Tata Salt 1kg", "category": "Staples", "mrp": 30,
        "prices": {"Blinkit": (28, True, 10), "Zepto": (26, True, 8), "BigBasket": (27, True, 45)},
    },
    {
        "name": "Aashirvaad Atta 5kg", "category": "Staples", "mrp": 289,
        "prices": {"Blinkit": (265, True, 12), "Zepto": (259, True, 9), "BigBasket": (262, True, 60)},
    },
    {
        "name": "Fortune Oil 1L", "category": "Staples", "mrp": 165,
        "prices": {"Blinkit": (145, True, 10), "Zepto": (149, True, 8), "BigBasket": (147, False, None)},
    },
    {
        "name": "Maggi 70g", "category": "Snacks", "mrp": 15,
        "prices": {"Blinkit": (14, True, 10), "Zepto": (15, True, 8), "BigBasket": (14, True, 45)},
    },
    {
        "name": "Amul Butter 100g", "category": "Dairy", "mrp": 62,
        "prices": {"Blinkit": (60, True, 10), "Zepto": (58, False, None), "BigBasket": (59, True, 45)},
    },
    {
        "name": "Parle-G 800g", "category": "Snacks", "mrp": 85,
        "prices": {"Blinkit": (80, False, None), "Zepto": (78, True, 8), "BigBasket": (79, True, 60)},
    },
]


def _image(name: str) -> str:
    return "https://placehold.co/300x300?text=" + name.replace(" ", "+")


class MockScraper(BaseScraper):
    def __init__(self, platform: str):
        self.platform = platform

    def search(self, query: str) -> list[RawProduct]:
        terms = query.lower().split()
        results: list[RawProduct] = []
        for row in MOCK_CATALOG:
            if self.platform not in row["prices"]:
                continue
            if terms and not all(t in row["name"].lower() for t in terms):
                continue
            price, in_stock, minutes = row["prices"][self.platform]
            results.append(
                RawProduct(
                    platform=self.platform,
                    name=row["name"],
                    price=Decimal(price),
                    mrp=Decimal(row["mrp"]),
                    image_url=_image(row["name"]),
                    in_stock=in_stock,
                    delivery_minutes=minutes,
                    category=row["category"],
                )
            )
        return results
