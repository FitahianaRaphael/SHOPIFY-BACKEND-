from pydantic import BaseModel, field_validator
from typing import Optional, List
from datetime import datetime


class CartItemCreate(BaseModel):
    product_id: int
    variant_id: Optional[int] = None
    quantity: int = 1

    @field_validator("quantity")
    @classmethod
    def qty_positive(cls, v):
        if v < 1:
            raise ValueError("Quantity must be at least 1")
        return v


class CartItemUpdate(BaseModel):
    quantity: int

    @field_validator("quantity")
    @classmethod
    def qty_positive(cls, v):
        if v < 1:
            raise ValueError("Quantity must be at least 1")
        return v


class CartItemOut(BaseModel):
    id: int
    product_id: int
    variant_id: Optional[int] = None
    quantity: int
    unit_price: float
    total_price: float
    model_config = {"from_attributes": True}


class CartOut(BaseModel):
    id: int
    user_id: int
    subtotal: float
    item_count: int
    discount_code: Optional[str] = None
    items: List[CartItemOut] = []
    model_config = {"from_attributes": True}


class ApplyDiscountRequest(BaseModel):
    code: str
