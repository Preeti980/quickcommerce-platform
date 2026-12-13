"""Product matching across platforms.

"Amul Taaza Milk 500 ml", "AMUL MILK (500ml)" -> same size + similar normalised name -> same product.
Strategy: 1) exact match on match_key  2) fuzzy match among products of the SAME size  3) create new.
"""
import re
from typing import Optional

from rapidfuzz import fuzz, process
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.catalog import Category, Product
from app.scrapers.base import RawProduct

FUZZY_THRESHOLD = 88  # tune on real data; higher = stricter
UNIT_RE = re.compile(r"(\d+(?:\.\d+)?)\s*(kg|gms|gm|g|ltr|litre|liter|l|ml|pcs|pc)\b", re.I)
NOISE = {"pack", "of", "fresh", "pouch", "bottle", "packet", "pkt"}

_TO_BASE = {  # unit -> (canonical base unit, multiplier)
    "kg": ("g", 1000), "g": ("g", 1), "gm": ("g", 1), "gms": ("g", 1),
    "l": ("ml", 1000), "ltr": ("ml", 1000), "litre": ("ml", 1000), "liter": ("ml", 1000), "ml": ("ml", 1),
    "pcs": ("pc", 1), "pc": ("pc", 1),
}


def extract_size(name: str) -> Optional[str]:
    """'Amul Milk 500 ml' -> '500ml'; '1000 g' -> '1kg'; '1 Ltr' -> '1l'."""
    m = UNIT_RE.search(name)
    if not m:
        return None
    value, (base, mult) = float(m.group(1)), _TO_BASE[m.group(2).lower()]
    amount = value * mult
    if base == "g" and amount >= 1000 and amount % 1000 == 0:
        return f"{int(amount // 1000)}kg"
    if base == "ml" and amount >= 1000 and amount % 1000 == 0:
        return f"{int(amount // 1000)}l"
    return f"{int(amount) if amount == int(amount) else amount}{base}"


def normalize_name(name: str) -> str:
    text = UNIT_RE.sub(" ", name.lower())
    text = re.sub(r"[^a-z0-9 ]+", " ", text)
    return " ".join(t for t in text.split() if t not in NOISE)


def make_match_key(name: str, size: Optional[str]) -> str:
    return f"{normalize_name(name)}|{size or ''}"


def _get_or_create_category(db: Session, name: Optional[str]) -> Optional[Category]:
    if not name:
        return None
    cat = db.scalar(select(Category).where(Category.name == name))
    if not cat:
        cat = Category(name=name)
        db.add(cat)
        db.flush()
    return cat


def resolve_product(db: Session, raw: RawProduct) -> Product:
    size = raw.size or extract_size(raw.name)
    key = make_match_key(raw.name, size)

    exact = db.scalar(select(Product).where(Product.match_key == key))
    if exact:
        return exact

    candidates = db.scalars(
        select(Product).where(Product.vendor_id.is_(None), Product.match_key.is_not(None))
    ).all()
    same_size = {p.id: p.match_key.split("|")[0] for p in candidates if (p.size or None) == (size or None)}
    if same_size:
        best = process.extractOne(
            normalize_name(raw.name), same_size, scorer=fuzz.token_sort_ratio, score_cutoff=FUZZY_THRESHOLD
        )
        if best:
            return db.get(Product, best[2])

    category = _get_or_create_category(db, raw.category)
    product = Product(
        name=raw.name,
        brand=raw.brand or raw.name.split()[0].title(),
        size=size,
        match_key=key,
        image_url=raw.image_url,
        category_id=category.id if category else None,
        is_active=True,
    )
    db.add(product)
    db.flush()
    return product
