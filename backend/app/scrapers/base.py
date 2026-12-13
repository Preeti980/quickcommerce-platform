from abc import ABC, abstractmethod
from dataclasses import dataclass
from decimal import Decimal
from typing import Optional


class ScraperError(Exception):
    """A platform could not be queried (network error, bad response, rate limited...)."""


class ScraperNotConfigured(ScraperError):
    """A live adapter was selected but no permitted data source is configured."""


@dataclass
class RawProduct:
    """Platform-agnostic shape every adapter must return."""

    platform: str
    name: str
    price: Decimal
    mrp: Optional[Decimal] = None
    image_url: Optional[str] = None
    in_stock: bool = True
    delivery_minutes: Optional[int] = None
    brand: Optional[str] = None
    size: Optional[str] = None
    category: Optional[str] = None
    external_id: Optional[str] = None


class BaseScraper(ABC):
    """Every platform adapter implements search(). Adding a platform = one new file
    + one line in registry.py. Nothing else in the app changes."""

    platform: str = ""

    @abstractmethod
    def search(self, query: str) -> list[RawProduct]:
        ...
