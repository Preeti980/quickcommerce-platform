from typing import Literal, Optional

from fastapi import APIRouter, Depends, Query, Response
from sqlalchemy.orm import Session

from app.core.deps import require_role
from app.core.exceptions import ConflictError, NotFoundError, ValidationFailed
from app.db.session import get_db
from app.models.catalog import Category
from app.repositories import accounts
from app.repositories import catalog as catalog_repo
from app.repositories import orders as order_repo
from app.schemas.catalog import ActiveIn, CategoryIn, CategoryOut, ProductOut, ProductUpdate, RefreshIn
from app.schemas.common import Message, Page
from app.schemas.order import OrderOut, SettleIn, SettleOut, VendorOut
from app.services import order_service, pipeline_service, product_service

router = APIRouter(prefix="/admin", tags=["admin"], dependencies=[Depends(require_role("admin"))])


def _vendor_out(v) -> VendorOut:
    return VendorOut(
        id=v.id, shop_name=v.shop_name, status=v.status, commission_rate=float(v.commission_rate),
        owner_name=v.user.name, owner_email=v.user.email, created_at=v.created_at,
    )


# ---- vendors ----
@router.get("/vendors", response_model=list[VendorOut])
def vendors(status: Optional[Literal["pending", "approved", "rejected"]] = None, db: Session = Depends(get_db)):
    return [_vendor_out(v) for v in accounts.list_vendors(db, status)]


def _set_vendor_status(db: Session, vendor_id: int, status: str) -> VendorOut:
    vendor = accounts.get_vendor(db, vendor_id)
    if not vendor:
        raise NotFoundError("Vendor not found")
    vendor.status = status
    db.commit()
    return _vendor_out(vendor)


@router.post("/vendors/{vendor_id}/approve", response_model=VendorOut)
def approve_vendor(vendor_id: int, db: Session = Depends(get_db)):
    return _set_vendor_status(db, vendor_id, "approved")


@router.post("/vendors/{vendor_id}/reject", response_model=VendorOut)
def reject_vendor(vendor_id: int, db: Session = Depends(get_db)):
    return _set_vendor_status(db, vendor_id, "rejected")


# ---- categories ----
@router.post("/categories", response_model=CategoryOut, status_code=201)
def create_category(data: CategoryIn, db: Session = Depends(get_db)):
    name = data.name.strip()
    if any(c.name.lower() == name.lower() for c in catalog_repo.list_categories(db)):
        raise ConflictError("Category already exists")
    if data.parent_id and not catalog_repo.get_category(db, data.parent_id):
        raise ValidationFailed("Parent category does not exist")
    cat = Category(name=name, parent_id=data.parent_id)
    db.add(cat)
    db.commit()
    return cat


@router.put("/categories/{category_id}", response_model=CategoryOut)
def update_category(category_id: int, data: CategoryIn, db: Session = Depends(get_db)):
    cat = catalog_repo.get_category(db, category_id)
    if not cat:
        raise NotFoundError("Category not found")
    if data.parent_id == category_id:
        raise ValidationFailed("A category cannot be its own parent")
    cat.name, cat.parent_id = data.name.strip(), data.parent_id
    db.commit()
    return cat


@router.delete("/categories/{category_id}", status_code=204)
def delete_category(category_id: int, db: Session = Depends(get_db)):
    cat = catalog_repo.get_category(db, category_id)
    if not cat:
        raise NotFoundError("Category not found")
    db.delete(cat)
    db.commit()
    return Response(status_code=204)


# ---- products ----
@router.get("/products", response_model=Page[ProductOut])
def all_products(
    q: Optional[str] = None,
    vendor_id: Optional[int] = None,
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
):
    rows, total = catalog_repo.search_marketplace(
        db, q=q, vendor_id=vendor_id, only_public=False, page=page, page_size=page_size
    )
    return Page(items=[product_service.to_out(p) for p in rows], total=total, page=page, page_size=page_size)


def _product_or_404(db: Session, product_id: int):
    p = catalog_repo.get_product(db, product_id)
    if not p or p.vendor_id is None:
        raise NotFoundError("Product not found")
    return p


@router.put("/products/{product_id}", response_model=ProductOut)
def edit_product(product_id: int, data: ProductUpdate, db: Session = Depends(get_db)):
    return product_service.update(db, _product_or_404(db, product_id), data)


@router.patch("/products/{product_id}/active", response_model=ProductOut)
def toggle_product(product_id: int, data: ActiveIn, db: Session = Depends(get_db)):
    return product_service.update(db, _product_or_404(db, product_id), ProductUpdate(is_active=data.is_active))


@router.delete("/products/{product_id}", status_code=204)
def delete_product(product_id: int, db: Session = Depends(get_db)):
    product_service.delete(db, _product_or_404(db, product_id))
    return Response(status_code=204)


# ---- orders / money ----
@router.get("/orders", response_model=list[OrderOut])
def all_orders(db: Session = Depends(get_db)):
    return [order_service.to_order_out(o) for o in order_repo.list_orders(db)]


@router.post("/commissions/settle", response_model=SettleOut)
def settle(data: SettleIn, db: Session = Depends(get_db)):
    return order_service.settle_commissions(db, data.vendor_id)


# ---- price pipeline ----
@router.post("/prices/refresh", response_model=Message)
def refresh_prices(data: RefreshIn, db: Session = Depends(get_db)):
    stats = pipeline_service.refresh_for_query(db, data.query)
    return Message(message=f"Saved {stats['prices_saved']} prices from {stats['platforms_ok']} platform(s). Errors: {stats['errors']}")
