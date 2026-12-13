from typing import Optional

from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload, selectinload

from app.models.order import Commission, Order, OrderItem


def _order_options():
    return (
        selectinload(Order.items).joinedload(OrderItem.vendor),
        joinedload(Order.payment),
        joinedload(Order.customer),
    )


def get_order(db: Session, order_id: int) -> Optional[Order]:
    return db.scalar(select(Order).where(Order.id == order_id).options(*_order_options()))


def list_orders(db: Session, customer_id: Optional[int] = None) -> list[Order]:
    stmt = select(Order).options(*_order_options()).order_by(Order.id.desc())
    if customer_id:
        stmt = stmt.where(Order.customer_id == customer_id)
    return list(db.scalars(stmt).unique())


def get_item(db: Session, item_id: int) -> Optional[OrderItem]:
    return db.scalar(
        select(OrderItem)
        .where(OrderItem.id == item_id)
        .options(joinedload(OrderItem.order).selectinload(Order.items), joinedload(OrderItem.commission))
    )


def list_vendor_items(db: Session, vendor_id: int, status: Optional[str] = None) -> list[OrderItem]:
    stmt = (
        select(OrderItem)
        .where(OrderItem.vendor_id == vendor_id)
        .options(joinedload(OrderItem.order).joinedload(Order.customer), joinedload(OrderItem.commission))
        .order_by(OrderItem.id.desc())
    )
    if status:
        stmt = stmt.where(OrderItem.vendor_status == status)
    return list(db.scalars(stmt).unique())


def list_commissions(db: Session, vendor_id: Optional[int] = None, settled: Optional[bool] = None):
    stmt = select(Commission).order_by(Commission.id.desc())
    if vendor_id:
        stmt = stmt.where(Commission.vendor_id == vendor_id)
    if settled is not None:
        stmt = stmt.where(Commission.settled.is_(settled))
    return list(db.scalars(stmt))
