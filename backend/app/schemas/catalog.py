from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class CategoryIn(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    parent_id: Optional[int] = None


class CategoryOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    parent_id: Optional[int] = None


class ProductIn(BaseModel):
    name: str = Field(min_length=2, max_length=255)
    category_id: Optional[int] = None
    brand: Optional[str] = Field(default=None, max_length=100)
    size: Optional[str] = Field(default=None, max_length=30)
    image_url: Optional[str] = Field(default=None, max_length=500)
    description: Optional[str] = Field(default=None, max_length=5000)
    price: float = Field(gt=0, le=10_000_000)
    quantity: int = Field(ge=0, le=1_000_000)


class ProductUpdate(BaseModel):
    name: Optional[str] = Field(default=None, min_length=2, max_length=255)
    category_id: Optional[int] = None
    brand: Optional[str] = Field(default=None, max_length=100)
    size: Optional[str] = Field(default=None, max_length=30)
    image_url: Optional[str] = Field(default=None, max_length=500)
    description: Optional[str] = Field(default=None, max_length=5000)
    price: Optional[float] = Field(default=None, gt=0, le=10_000_000)
    quantity: Optional[int] = Field(default=None, ge=0, le=1_000_000)
    is_active: Optional[bool] = None


class ProductOut(BaseModel):
    id: int
    name: str
    brand: Optional[str]
    size: Optional[str]
    image_url: Optional[str]
    description: Optional[str]
    price: Optional[float]
    category_id: Optional[int]
    category_name: Optional[str]
    vendor_id: Optional[int]
    vendor_name: Optional[str]
    quantity: int
    is_active: bool


class ActiveIn(BaseModel):
    is_active: bool


# ---- price comparison ----
class PlatformPriceOut(BaseModel):
    platform: str
    price: float
    mrp: Optional[float]
    discount_pct: Optional[float]
    in_stock: bool
    delivery_minutes: Optional[int]
    scraped_at: datetime
    is_lowest: bool = False


class CompareProductOut(BaseModel):
    id: int
    name: str
    brand: Optional[str]
    size: Optional[str]
    image_url: Optional[str]
    category: Optional[str]
    prices: list[PlatformPriceOut]
    lowest_price: Optional[float]
    lowest_platform: Optional[str]
    last_updated: Optional[datetime]


class RefreshIn(BaseModel):
    query: str = Field(min_length=1, max_length=100)


class PlatformOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    is_active: bool
