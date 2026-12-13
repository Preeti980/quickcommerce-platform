import logging

from app.core.config import settings
from app.scrapers.base import BaseScraper, ScraperNotConfigured
from app.scrapers.mock import MockScraper
from app.scrapers.platforms import blinkit_scraper, zepto_scraper

log = logging.getLogger(__name__)

MOCK_PLATFORMS = ["Blinkit", "Zepto", "BigBasket"]

# Factories, so a missing config only disables that one platform.
LIVE_FACTORIES = {
    "Blinkit": blinkit_scraper,
    "Zepto": zepto_scraper,
    # "NewPlatform": new_platform_scraper,   <- add a platform here
}


def get_scrapers(mode: str | None = None) -> list[BaseScraper]:
    mode = mode or settings.SCRAPER_MODE
    if mode == "mock":
        return [MockScraper(p) for p in MOCK_PLATFORMS]
    scrapers: list[BaseScraper] = []
    for name, factory in LIVE_FACTORIES.items():
        try:
            scrapers.append(factory())
        except ScraperNotConfigured as exc:
            log.warning("Skipping %s: %s", name, exc)
    return scrapers
