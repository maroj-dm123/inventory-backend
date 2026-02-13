from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, Field


class ProductBase(BaseModel):
    name: str = Field(..., max_length=255)
    category: str = Field(..., max_length=100)
    price: float = Field(..., ge=0)


class ProductCreate(ProductBase):
    initial_stock: int = Field(default=0, ge=0)


class ProductUpdate(BaseModel):
    name: Optional[str] = Field(None, max_length=255)
    category: Optional[str] = Field(None, max_length=100)
    price: Optional[float] = Field(None, ge=0)


class ProductRead(ProductBase):
    id: int
    current_stock: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class StockAdjustment(BaseModel):
    delta: int
    reason: str


class OrderItemCreate(BaseModel):
    product_id: int
    quantity: int = Field(..., gt=0)


class OrderCreate(BaseModel):
    customer_name: Optional[str] = None
    items: List[OrderItemCreate]


class OrderItemRead(BaseModel):
    product_id: int
    quantity: int
    unit_price: float
    line_total: float

    class Config:
        from_attributes = True


class OrderRead(BaseModel):
    id: int
    customer_name: Optional[str]
    status: str
    total_amount: float
    created_at: datetime
    items: List[OrderItemRead]

    class Config:
        from_attributes = True


class LowStockProduct(BaseModel):
    id: int
    name: str
    category: str
    current_stock: int


class SalesReportEntry(BaseModel):
    product_id: int
    product_name: str
    total_quantity: int
    total_revenue: float


class ForecastResult(BaseModel):
    product_id: int
    horizon_days: int
    forecasted_quantity: float
    generated_at: datetime
    model_version: str


class RestockRecommendation(BaseModel):
    product_id: int
    current_stock: int
    forecasted_demand: float
    recommended_restock: float


