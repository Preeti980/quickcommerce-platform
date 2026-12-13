"""Generic adapter for a *permitted* JSON data source.

Use it with an official partner/affiliate API or a licensed data provider.
It deliberately does NOT try to defeat bot protection (Cloudflare, CAPTCHAs, etc.):
that would breach most platforms' terms of service. What it does show is the
engineering you need for any real feed: timeouts, retries with exponential backoff,
Retry-After handling, pagination, polite rate limiting and defensive JSON parsing.
"""
import logging
import time
from decimal import Decimal, InvalidOperation
from typing import Any, Optional

import requests

from app.scrapers.base import BaseScraper, RawProduct, ScraperError, ScraperNotConfigured

log = logging.getLogger(__name__)

# Where each RawProduct field lives inside one item of the API response (dotted paths).
DEFAULT_FIELD_MAP = {
    "name": "name",
    "price": "price",
    "mrp": "mrp",
    "image_url": "image",
    "in_stock": "available",
    "delivery_minutes": "eta_minutes",
    "brand": "brand",
    "size": "unit",
    "external_id": "id",
}


def dig(obj: Any, path: str, default=None):
    """dig({'a': {'b': 1}}, 'a.b') -> 1"""
    cur = obj
    for part in path.split("."):
        if isinstance(cur, dict) and part in cur:
            cur = cur[part]
        else:
            return default
    return cur


def to_decimal(value) -> Optional[Decimal]:
    if value is None or value == "":
        return None
    try:
        return Decimal(str(value).replace("₹", "").replace(",", "").strip())
    except InvalidOperation:
        return None


class JsonApiScraper(BaseScraper):
    def __init__(
        self,
        platform: str,
        base_url: str,
        api_key: str = "",
        field_map: Optional[dict] = None,
        items_path: str = "items",
        query_param: str = "q",
        page_param: str = "page",
        max_pages: int = 3,
        retries: int = 3,
        delay_seconds: float = 1.0,
        timeout: float = 10.0,
    ):
        if not base_url:
            raise ScraperNotConfigured(
                f"{platform}: no permitted data source configured "
                f"(set {platform.upper()}_API_URL in .env)"
            )
        self.platform = platform
        self.base_url = base_url
        self.field_map = {**DEFAULT_FIELD_MAP, **(field_map or {})}
        self.items_path = items_path
        self.query_param = query_param
        self.page_param = page_param
        self.max_pages = max_pages
        self.retries = retries
        self.delay = delay_seconds
        self.timeout = timeout
        self.session = requests.Session()
        self.session.headers.update({"Accept": "application/json", "User-Agent": "QuickCommerceCompare/1.0"})
        if api_key:
            self.session.headers["Authorization"] = f"Bearer {api_key}"

    # ---- HTTP with retries / backoff -------------------------------------------------
    def _get(self, params: dict) -> dict:
        last_error: Exception | None = None
        for attempt in range(self.retries):
            try:
                resp = self.session.get(self.base_url, params=params, timeout=self.timeout)
                if resp.status_code == 429:  # rate limited -> honour Retry-After
                    wait = float(resp.headers.get("Retry-After", 2 ** attempt))
                    log.warning("%s rate limited, sleeping %.1fs", self.platform, wait)
                    time.sleep(wait)
                    continue
                if resp.status_code in (401, 403):
                    raise ScraperError(f"{self.platform}: access denied ({resp.status_code}); check credentials/permission")
                resp.raise_for_status()
                return resp.json()
            except ScraperError:
                raise
            except (requests.RequestException, ValueError) as exc:
                last_error = exc
                time.sleep(2 ** attempt * 0.5)
        raise ScraperError(f"{self.platform}: request failed after {self.retries} attempts: {last_error}")

    # ---- parsing ---------------------------------------------------------------------
    def _parse_item(self, item: dict) -> Optional[RawProduct]:
        get = lambda field: dig(item, self.field_map[field])  # noqa: E731
        name, price = get("name"), to_decimal(get("price"))
        if not name or price is None:
            return None  # skip malformed rows instead of failing the whole run
        minutes = get("delivery_minutes")
        return RawProduct(
            platform=self.platform,
            name=str(name),
            price=price,
            mrp=to_decimal(get("mrp")),
            image_url=get("image_url"),
            in_stock=bool(get("in_stock") if get("in_stock") is not None else True),
            delivery_minutes=int(minutes) if str(minutes).isdigit() else None,
            brand=get("brand"),
            size=get("size"),
            external_id=str(get("external_id")) if get("external_id") is not None else None,
        )

    def search(self, query: str) -> list[RawProduct]:
        results: list[RawProduct] = []
        for page in range(1, self.max_pages + 1):
            data = self._get({self.query_param: query, self.page_param: page})
            items = dig(data, self.items_path, []) or []
            if not items:
                break
            results.extend(p for p in map(self._parse_item, items) if p)
            time.sleep(self.delay)  # be polite between pages
        return results
