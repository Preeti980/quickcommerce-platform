from typing import Literal, Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.repositories import catalog as repo
from app.schemas.catalog import CategoryOut, ProductOut
from app.schemas.common import Page
from app.services import product_service

router = APIRouter(tags=["storefront"])


@router.get("/categories", response_model=list[CategoryOut])
def categories(db: Session = Depends(get_db)):
    return repo.list_categories(db)


@router.get("/products", response_model=Page[ProductOut])
def list_products(
    q: Optional[str] = Query(None, max_length=100),
    category_id: Optional[int] = None,
    vendor_id: Optional[int] = None,
    min_price: Optional[float] = Query(None, ge=0),
    max_price: Optional[float] = Query(None, ge=0),
    sort: Literal["newest", "price_asc", "price_desc", "name"] = "newest",
    page: int = Query(1, ge=1),
    page_size: int = Query(12, ge=1, le=100),
    db: Session = Depends(get_db),
):
    rows, total = repo.search_marketplace(
        db, q=q, category_id=category_id, vendor_id=vendor_id, min_price=min_price,
        max_price=max_price, sort=sort, page=page, page_size=page_size,
    )
    return Page(items=[product_service.to_out(p) for p in rows], total=total, page=page, page_size=page_size)


@router.get("/products/{product_id}", response_model=ProductOut)
def product_detail(product_id: int, db: Session = Depends(get_db)):
    return product_service.get_public(db, product_id)
