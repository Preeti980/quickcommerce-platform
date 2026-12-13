from typing import Optional

from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session, joinedload

from app.models.catalog import Category, Platform, Product, ProductPrice
from app.models.user import Vendor


# ---------- categories / platforms ----------
def list_categories(db: Session) -> list[Category]:
    return list(db.scalars(select(Category).order_by(Category.name)))


def get_category(db: Session, category_id: int) -> Optional[Category]:
    return db.get(Category, category_id)


def get_platform_by_name(db: Session, name: str) -> Optional[Platform]:
    return db.scalar(select(Platform).where(Platform.name == name))


def get_or_create_platform(db: Session, name: str) -> Platform:
    platform = get_platform_by_name(db, name)
    if not platform:
        platform = Platform(name=name, is_active=True)
        db.add(platform)
        db.flush()
    return platform


def list_platforms(db: Session) -> list[Platform]:
    return list(db.scalars(select(Platform).order_by(Platform.name)))


# ---------- marketplace products ----------
def _product_loader():
    return (joinedload(Product.inventory), joinedload(Product.category), joinedload(Product.vendor))


def get_product(db: Session, product_id: int) -> Optional[Product]:
    return db.scalar(select(Product).where(Product.id == product_id).options(*_product_loader()))


def search_marketplace(
    db: Session,
    *,
    q: Optional[str] = None,
    category_id: Optional[int] = None,
    vendor_id: Optional[int] = None,
    min_price: Optional[float] = None,
    max_price: Optional[float] = None,
    sort: str = "newest",
    only_public: bool = True,
    page: int = 1,
    page_size: int = 12,
) -> tuple[list[Product], int]:
    """Single query builder reused by the storefront, vendor dashboard and admin panel."""
    stmt = select(Product).where(Product.vendor_id.is_not(None))
    if only_public:
        stmt = stmt.join(Vendor, Vendor.id == Product.vendor_id).where(
            Product.is_active.is_(True), Vendor.status == "approved"
        )
    if vendor_id:
        stmt = stmt.where(Product.vendor_id == vendor_id)
    if category_id:
        stmt = stmt.where(Product.category_id == category_id)
    for term in (q or "").split():
        like = f"%{term}%"
        stmt = stmt.where(or_(Product.name.ilike(like), Product.brand.ilike(like)))
    if min_price is not None:
        stmt = stmt.where(Product.price >= min_price)
    if max_price is not None:
        stmt = stmt.where(Product.price <= max_price)

    total = db.scalar(select(func.count()).select_from(stmt.subquery())) or 0
    order = {
        "price_asc": Product.price.asc(),
        "price_desc": Product.price.desc(),
        "name": Product.name.asc(),
    }.get(sort, Product.id.desc())
    rows = db.scalars(
        stmt.options(*_product_loader()).order_by(order).offset((page - 1) * page_size).limit(page_size)
    ).unique()
    return list(rows), total


# ---------- price comparison ----------
def search_catalog_products(db: Session, q: Optional[str]) -> list[Product]:
    stmt = select(Product).where(Product.vendor_id.is_(None), Product.is_active.is_(True))
    for term in (q or "").split():
        like = f"%{term}%"
        stmt = stmt.where(or_(Product.name.ilike(like), Product.brand.ilike(like)))
    return list(db.scalars(stmt.options(joinedload(Product.category))).unique())


def latest_prices(db: Session, product_ids: list[int]) -> dict[int, list[ProductPrice]]:
    """Newest snapshot per (product, platform), grouped by product."""
    if not product_ids:
        return {}
    rows = db.scalars(
        select(ProductPrice)
        .where(ProductPrice.product_id.in_(product_ids))
        .options(joinedload(ProductPrice.platform))
        .order_by(ProductPrice.scraped_at.desc(), ProductPrice.id.desc())
    ).unique()
    seen: set[tuple[int, int]] = set()
    grouped: dict[int, list[ProductPrice]] = {}
    for row in rows:
        key = (row.product_id, row.platform_id)
        if key in seen:
            continue
        seen.add(key)
        grouped.setdefault(row.product_id, []).append(row)
    return grouped
