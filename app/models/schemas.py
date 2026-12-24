from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class ProductBase(BaseModel):
    sku: str = Field(min_length=1, max_length=64)
    name: str = Field(min_length=1, max_length=200)
    description: str | None = Field(default=None, max_length=2000)
    price: float = Field(ge=0)


class ProductCreate(ProductBase):
    quantity: int = Field(default=0, ge=0)


class ProductUpdate(BaseModel):
    """Partial update. Stock is changed only through the stock endpoints."""

    name: str | None = Field(default=None, min_length=1, max_length=200)
    description: str | None = Field(default=None, max_length=2000)
    price: float | None = Field(default=None, ge=0)


class ProductRead(ProductBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    quantity: int
    reserved: int
    available: int
    created_at: datetime
    updated_at: datetime


class StockAdjustment(BaseModel):
    delta: int = Field(description="Units to add (positive) or remove (negative).")
    reason: str | None = Field(default=None, max_length=200)


class Reservation(BaseModel):
    quantity: int = Field(gt=0)
