"""Checkout with vendor-wise order splitting, commission calculation and settlement."""
import uuid
from collections import defaultdict
from datetime import datetime, timezone
from decimal import ROUND_HALF_UP, Decimal
from typing import Optional

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.exceptions import ConflictError, NotFoundError, PermissionDeniedError, ValidationFailed
from app.models.catalog import Product
from app.models.enums import ITEM_RANK, ITEM_TRANSITIONS, ItemStatus, PaymentStatus
from app.models.order import Commission, Order, OrderItem, Payment
from app.models.user import User, Vendor
from app.repositories import orders as repo
from app.schemas.order import (
    CheckoutIn, EarningsOut, OrderItemOut, OrderOut, SettleOut, VendorOrderItemOut,
)

CENT = Decimal("0.01")


def money(value: Decimal) -> Decimal:
    return value.quantize(CENT, rounding=ROUND_HALF_UP)


# ---------------- checkout ----------------
def checkout(db: Session, customer: User, data: CheckoutIn) -> OrderOut:
    qty_by_product: dict[int, int] = defaultdict(int)
    for item in data.items:  # merge duplicate lines for the same product
        qty_by_product[item.product_id] += item.quantity

    products = {
        p.id: p
        for p in db.scalars(select(Product).where(Product.id.in_(list(qty_by_product))).with_for_update())
    }
    order = Order(customer_id=customer.id, shipping_address=data.shipping_address.strip(), total=Decimal("0"))
    total = Decimal("0")

    for product_id, qty in qty_by_product.items():
        product = products.get(product_id)
        if not product or product.vendor_id is None or not product.is_active:
            raise NotFoundError(f"Product {product_id} is not available")
        vendor: Vendor = product.vendor
        if vendor.status != "approved":
            raise ValidationFailed(f"'{product.name}' is not available right now")
        stock = product.inventory.quantity if product.inventory else 0
        if stock < qty:
            raise ConflictError(f"Only {stock} left of '{product.name}'")

        product.inventory.quantity = stock - qty
        line_total = money(product.price * qty)
        total += line_total

        item = OrderItem(
            product_id=product.id,
            vendor_id=vendor.id,  # <- this column is what splits the order per vendor
            product_name=product.name,
            quantity=qty,
            unit_price=product.price,
        )
        rate = Decimal(vendor.commission_rate)
        commission_amt = money(line_total * rate)
        item.commission = Commission(
            vendor_id=vendor.id,
            gross=line_total,
            rate=rate,
            commission_amt=commission_amt,
            vendor_payout=line_total - commission_amt,
        )
        order.items.append(item)

    order.total = total
    order.payment = Payment(
        amount=total,
        method=data.payment_method,
        # Demo: online methods are treated as paid instantly; COD is collected on delivery.
        status=PaymentStatus.pending.value if data.payment_method == "cod" else PaymentStatus.paid.value,
        txn_ref=uuid.uuid4().hex[:16],
    )
    db.add(order)
    db.commit()
    return to_order_out(repo.get_order(db, order.id))


# ---------------- vendor status updates ----------------
def recompute_order_status(order: Order) -> None:
    """Order status = the slowest non-cancelled item."""
    active = [i.vendor_status for i in order.items if i.vendor_status != ItemStatus.cancelled.value]
    if not active:
        order.status = ItemStatus.cancelled.value
        return
    slowest = min(active, key=lambda s: ITEM_RANK[s])
    order.status = slowest


def update_item_status(db: Session, vendor: Vendor, item_id: int, new_status: str) -> VendorOrderItemOut:
    item = repo.get_item(db, item_id)
    if not item:
        raise NotFoundError("Order item not found")
    if item.vendor_id != vendor.id:
        raise PermissionDeniedError("This order item belongs to another vendor")
    if new_status not in ITEM_TRANSITIONS[item.vendor_status]:
        raise ValidationFailed(f"Cannot change status from '{item.vendor_status}' to '{new_status}'")

    item.vendor_status = new_status
    if new_status == ItemStatus.cancelled.value:  # put the stock back
        if item.product.inventory:
            item.product.inventory.quantity += item.quantity
        if item.commission:
            db.delete(item.commission)
    if new_status == ItemStatus.delivered.value and item.order.payment and item.order.payment.method == "cod":
        if all(i.vendor_status in ("delivered", "cancelled") for i in item.order.items):
            item.order.payment.status = PaymentStatus.paid.value
    recompute_order_status(item.order)
    db.commit()
    return to_vendor_item_out(repo.get_item(db, item.id), db)


# ---------------- settlement ----------------
def settle_commissions(db: Session, vendor_id: Optional[int] = None) -> SettleOut:
    """Pay out vendors for DELIVERED items only. Returns what was settled."""
    count, total = 0, Decimal("0")
    for c in repo.list_commissions(db, vendor_id=vendor_id, settled=False):
        if c.order_item.vendor_status != ItemStatus.delivered.value:
            continue
        c.settled = True
        c.settled_at = datetime.now(timezone.utc)
        count += 1
        total += c.vendor_payout
    db.commit()
    return SettleOut(settled_items=count, total_payout=float(total))


def vendor_earnings(db: Session, vendor_id: int) -> EarningsOut:
    rows = repo.list_commissions(db, vendor_id=vendor_id)
    gross = sum((c.gross for c in rows), Decimal("0"))
    commission = sum((c.commission_amt for c in rows), Decimal("0"))
    payout = sum((c.vendor_payout for c in rows), Decimal("0"))
    settled = sum((c.vendor_payout for c in rows if c.settled), Decimal("0"))
    return EarningsOut(
        gross=float(gross), commission=float(commission), payout=float(payout),
        settled_payout=float(settled), unsettled_payout=float(payout - settled),
    )


# ---------------- mappers ----------------
def to_order_out(o: Order) -> OrderOut:
    return OrderOut(
        id=o.id,
        status=o.status,
        total=float(o.total),
        shipping_address=o.shipping_address,
        created_at=o.created_at,
        payment_method=o.payment.method if o.payment else None,
        payment_status=o.payment.status if o.payment else None,
        customer_name=o.customer.name if o.customer else None,
        items=[
            OrderItemOut(
                id=i.id, product_id=i.product_id, product_name=i.product_name, vendor_id=i.vendor_id,
                vendor_name=i.vendor.shop_name, quantity=i.quantity, unit_price=float(i.unit_price),
                line_total=float(i.line_total), vendor_status=i.vendor_status,
            )
            for i in o.items
        ],
    )


def to_vendor_item_out(i: OrderItem, db: Session) -> VendorOrderItemOut:
    order = i.order
    customer = order.customer if "customer" in order.__dict__ else db.get(User, order.customer_id)
    c = i.commission
    return VendorOrderItemOut(
        id=i.id, order_id=i.order_id, product_name=i.product_name, quantity=i.quantity,
        unit_price=float(i.unit_price), line_total=float(i.line_total),
        commission_amt=float(c.commission_amt) if c else 0.0,
        vendor_payout=float(c.vendor_payout) if c else 0.0,
        vendor_status=i.vendor_status, customer_name=customer.name,
        shipping_address=order.shipping_address, created_at=order.created_at,
    )


def get_my_order(db: Session, customer: User, order_id: int) -> OrderOut:
    order = repo.get_order(db, order_id)
    if not order or order.customer_id != customer.id:
        raise NotFoundError("Order not found")
    return to_order_out(order)
