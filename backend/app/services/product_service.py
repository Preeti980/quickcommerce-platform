from decimal import Decimal
from typing import Optional

from sqlalchemy.orm import Session

from app.core.exceptions import NotFoundError, PermissionDeniedError, ValidationFailed
from app.models.catalog import Inventory, Product
from app.models.order import OrderItem
from app.models.user import Vendor
from app.repositories import catalog as repo
from app.schemas.catalog import ProductIn, ProductOut, ProductUpdate
from sqlalchemy import select


def to_out(p: Product) -> ProductOut:
    return ProductOut(
        id=p.id,
        name=p.name,
        brand=p.brand,
        size=p.size,
        image_url=p.image_url,
        description=p.description,
        price=float(p.price) if p.price is not None else None,
        category_id=p.category_id,
        category_name=p.category.name if p.category else None,
        vendor_id=p.vendor_id,
        vendor_name=p.vendor.shop_name if p.vendor else None,
        quantity=p.inventory.quantity if p.inventory else 0,
        is_active=p.is_active,
    )


def _check_category(db: Session, category_id: Optional[int]) -> None:
    if category_id is not None and not repo.get_category(db, category_id):
        raise ValidationFailed("Category does not exist")


def get_public(db: Session, product_id: int) -> ProductOut:
    p = repo.get_product(db, product_id)
    if not p or p.vendor_id is None or not p.is_active or p.vendor.status != "approved":
        raise NotFoundError("Product not found")
    return to_out(p)


def create_for_vendor(db: Session, vendor: Vendor, data: ProductIn) -> ProductOut:
    _check_category(db, data.category_id)
    product = Product(
        vendor_id=vendor.id,
        category_id=data.category_id,
        name=data.name.strip(),
        brand=data.brand,
        size=data.size,
        image_url=data.image_url,
        description=data.description,
        price=Decimal(str(data.price)),
        is_active=True,
    )
    product.inventory = Inventory(quantity=data.quantity)
    db.add(product)
    db.commit()
    return to_out(repo.get_product(db, product.id))


def _owned(db: Session, vendor: Vendor, product_id: int) -> Product:
    p = repo.get_product(db, product_id)
    if not p or p.vendor_id is None:
        raise NotFoundError("Product not found")
    if p.vendor_id != vendor.id:
        raise PermissionDeniedError("You can only manage your own products")
    return p


def update(db: Session, product: Product, data: ProductUpdate) -> ProductOut:
    changes = data.model_dump(exclude_unset=True)
    if "category_id" in changes:
        _check_category(db, changes["category_id"])
    quantity = changes.pop("quantity", None)
    if "price" in changes and changes["price"] is not None:
        changes["price"] = Decimal(str(changes["price"]))
    for field, value in changes.items():
        setattr(product, field, value)
    if quantity is not None:
        if product.inventory:
            product.inventory.quantity = quantity
        else:
            product.inventory = Inventory(quantity=quantity)
    db.commit()
    return to_out(repo.get_product(db, product.id))


def update_for_vendor(db: Session, vendor: Vendor, product_id: int, data: ProductUpdate) -> ProductOut:
    return update(db, _owned(db, vendor, product_id), data)


def delete(db: Session, product: Product) -> None:
    """Hard delete when never ordered; otherwise soft delete so order history stays intact."""
    ordered = db.scalar(select(OrderItem.id).where(OrderItem.product_id == product.id).limit(1))
    if ordered:
        product.is_active = False
    else:
        db.delete(product)
    db.commit()


def delete_for_vendor(db: Session, vendor: Vendor, product_id: int) -> None:
    delete(db, _owned(db, vendor, product_id))
