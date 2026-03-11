from pydantic import BaseModel, field_validator
from typing import Optional
from datetime import datetime


class ReviewCreate(BaseModel):
    product_id: int
    rating: float
    title: Optional[str] = None
    body: Optional[str] = None

    @field_validator("rating")
    @classmethod
    def rating_range(cls, v):
        if not (1.0 <= v <= 5.0):
            raise ValueError("Rating must be between 1 and 5")
        return round(v, 1)


class ReviewUpdate(BaseModel):
    rating: Optional[float] = None
    title: Optional[str] = None
    body: Optional[str] = None


class ReviewOut(BaseModel):
    id: int
    product_id: int
    user_id: int
    rating: float
    title: Optional[str] = None
    body: Optional[str] = None
    is_verified_purchase: bool
    is_published: bool
    helpful_votes: int
    created_at: datetime
    model_config = {"from_attributes": True}
