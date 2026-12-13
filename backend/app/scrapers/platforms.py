"""Live adapters for Blinkit and Zepto.

They only work when you configure a data source you are *permitted* to use
(official partner API, affiliate feed, or licensed data provider) in .env.
If the provider's JSON differs from DEFAULT_FIELD_MAP, pass a custom field_map.
"""
from app.core.config import settings
from app.scrapers.http_json import JsonApiScraper


def blinkit_scraper() -> JsonApiScraper:
    return JsonApiScraper("Blinkit", settings.BLINKIT_API_URL, settings.BLINKIT_API_KEY)


def zepto_scraper() -> JsonApiScraper:
    return JsonApiScraper("Zepto", settings.ZEPTO_API_URL, settings.ZEPTO_API_KEY)
