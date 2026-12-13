from typing import Optional

from fastapi import APIRouter, Depends, Query, Response
from sqlalchemy.orm import Session

from app.core.deps import get_approved_vendor, get_current_vendor
from app.db.session import get_db
from app.models.user import Vendor
from app.repositories import catalog as repo
from app.repositories import orders as order_repo
from app.schemas.auth import UserOut
from app.schemas.catalog import ProductIn, ProductOut, ProductUpdate
from app.schemas.common import Page
from app.schemas.order import EarningsOut, StatusUpdateIn, VendorOrderItemOut
from app.services import order_service, product_service

router = APIRouter(prefix="/vendor", tags=["vendor"])


@router.get("/me", response_model=UserOut)
def vendor_profile(vendor: Vendor = Depends(get_current_vendor)):
    return vendor.user


@router.get("/products", response_model=Page[ProductOut])
def my_products(
    q: Optional[str] = None,
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    vendor: Vendor = Depends(get_current_vendor),
    db: Session = Depends(get_db),
):
    rows, total = repo.search_marketplace(
        db, q=q, vendor_id=vendor.id, only_public=False, page=page, page_size=page_size
    )
    return Page(items=[product_service.to_out(p) for p in rows], total=total, page=page, page_size=page_size)


@router.post("/products", response_model=ProductOut, status_code=201)
def add_product(data: ProductIn, vendor: Vendor = Depends(get_approved_vendor), db: Session = Depends(get_db)):
    return product_service.create_for_vendor(db, vendor, data)


@router.put("/products/{product_id}", response_model=ProductOut)
def edit_product(
    product_id: int, data: ProductUpdate, vendor: Vendor = Depends(get_approved_vendor), db: Session = Depends(get_db)
):
    return product_service.update_for_vendor(db, vendor, product_id, data)


@router.delete("/products/{product_id}", status_code=204)
def remove_product(product_id: int, vendor: Vendor = Depends(get_approved_vendor), db: Session = Depends(get_db)):
    product_service.delete_for_vendor(db, vendor, product_id)
    return Response(status_code=204)


@router.get("/orders", response_model=list[VendorOrderItemOut])
def my_orders(
    status: Optional[str] = None, vendor: Vendor = Depends(get_current_vendor), db: Session = Depends(get_db)
):
    return [order_service.to_vendor_item_out(i, db) for i in order_repo.list_vendor_items(db, vendor.id, status)]


@router.patch("/orders/items/{item_id}/status", response_model=VendorOrderItemOut)
def set_order_status(
    item_id: int, data: StatusUpdateIn, vendor: Vendor = Depends(get_approved_vendor), db: Session = Depends(get_db)
):
    return order_service.update_item_status(db, vendor, item_id, data.status)


@router.get("/earnings", response_model=EarningsOut)
def earnings(vendor: Vendor = Depends(get_current_vendor), db: Session = Depends(get_db)):
    return order_service.vendor_earnings(db, vendor.id)
