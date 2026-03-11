from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime
from app.models.discount import DiscountType, DiscountTarget


class DiscountCreate(BaseModel):
    code: str
    title: Optional[str] = None
    type: DiscountType
    value: float
    target: DiscountTarget = DiscountTarget.ALL
    target_ids: List[int] = []
    min_purchase_amount: float = 0
    min_quantity: int = 0
    usage_limit: Optional[int] = None
    usage_limit_per_customer: int = 1
    once_per_customer: bool = False
    is_active: bool = True
    starts_at: Optional[datetime] = None
    ends_at: Optional[datetime] = None


class DiscountOut(BaseModel):
    id: int
    code: str
    title: Optional[str] = None
    type: DiscountType
    value: float
    is_active: bool
    usage_count: int
    usage_limit: Optional[int] = None
    starts_at: Optional[datetime] = None
    ends_at: Optional[datetime] = None
    created_at: datetime
    model_config = {"from_attributes": True}


class DiscountApplyResult(BaseModel):
    valid: bool
    discount_amount: float
    message: str
