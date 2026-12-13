from enum import Enum


class Role(str, Enum):
    customer = "customer"
    vendor = "vendor"
    admin = "admin"


class VendorStatus(str, Enum):
    pending = "pending"
    approved = "approved"
    rejected = "rejected"


class ItemStatus(str, Enum):
    pending = "pending"
    confirmed = "confirmed"
    shipped = "shipped"
    delivered = "delivered"
    cancelled = "cancelled"


# Allowed vendor-driven transitions for an order item.
ITEM_TRANSITIONS: dict[str, set[str]] = {
    ItemStatus.pending.value: {ItemStatus.confirmed.value, ItemStatus.cancelled.value},
    ItemStatus.confirmed.value: {ItemStatus.shipped.value, ItemStatus.cancelled.value},
    ItemStatus.shipped.value: {ItemStatus.delivered.value},
    ItemStatus.delivered.value: set(),
    ItemStatus.cancelled.value: set(),
}

# Rank used to derive the overall order status (the slowest active item wins).
ITEM_RANK = {"pending": 0, "confirmed": 1, "shipped": 2, "delivered": 3}


class PaymentStatus(str, Enum):
    pending = "pending"
    paid = "paid"
    failed = "failed"
    refunded = "refunded"
