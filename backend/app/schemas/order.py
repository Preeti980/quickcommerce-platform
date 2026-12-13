from datetime import datetime
from typing import Literal, Optional

from pydantic import BaseModel, Field


class CartItemIn(BaseModel):
    product_id: int
    quantity: int = Field(ge=1, le=100)


class CheckoutIn(BaseModel):
    items: list[CartItemIn] = Field(min_length=1, max_length=50)
    shipping_address: str = Field(min_length=5, max_length=500)
    payment_method: Literal["cod", "card", "upi"] = "cod"


class OrderItemOut(BaseModel):
    id: int
    product_id: int
    product_name: str
    vendor_id: int
    vendor_name: str
    quantity: int
    unit_price: float
    line_total: float
    vendor_status: str


class OrderOut(BaseModel):
    id: int
    status: str
    total: float
    shipping_address: str
    created_at: datetime
    payment_method: Optional[str]
    payment_status: Optional[str]
    customer_name: Optional[str] = None
    items: list[OrderItemOut]


class StatusUpdateIn(BaseModel):
    status: Literal["confirmed", "shipped", "delivered", "cancelled"]


class VendorOrderItemOut(BaseModel):
    id: int
    order_id: int
    product_name: str
    quantity: int
    unit_price: float
    line_total: float
    commission_amt: float
    vendor_payout: float
    vendor_status: str
    customer_name: str
    shipping_address: str
    created_at: datetime


class EarningsOut(BaseModel):
    gross: float
    commission: float
    payout: float
    settled_payout: float
    unsettled_payout: float


class VendorOut(BaseModel):
    id: int
    shop_name: str
    status: str
    commission_rate: float
    owner_name: str
    owner_email: str
    created_at: datetime


class SettleIn(BaseModel):
    vendor_id: Optional[int] = None


class SettleOut(BaseModel):
    settled_items: int
    total_payout: float
