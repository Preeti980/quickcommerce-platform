from typing import Literal, Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.repositories import catalog as repo
from app.schemas.catalog import CompareProductOut, PlatformOut
from app.services import compare_service

router = APIRouter(prefix="/compare", tags=["price comparison"])


@router.get("", response_model=list[CompareProductOut])
def compare_prices(
    q: Optional[str] = Query(None, max_length=100, description="Product name, e.g. 'amul milk'"),
    sort: Literal["price_asc", "price_desc", "discount_desc", "name"] = "price_asc",
    platform: Optional[str] = Query(None, max_length=60),
    in_stock: Optional[bool] = None,
    min_price: Optional[float] = Query(None, ge=0),
    max_price: Optional[float] = Query(None, ge=0),
    live: bool = Query(False, description="Force a fresh scrape before answering"),
    db: Session = Depends(get_db),
):
    return compare_service.compare(
        db, q=q, sort=sort, platform=platform, in_stock=in_stock,
        min_price=min_price, max_price=max_price, live=live,
    )


@router.get("/platforms", response_model=list[PlatformOut])
def platforms(db: Session = Depends(get_db)):
    return repo.list_platforms(db)
