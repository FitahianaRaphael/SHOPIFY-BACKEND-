import enum
from sqlalchemy import (Column, Integer, String, Float, Boolean, DateTime,
                        Enum, ForeignKey, JSON)
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base


class DiscountType(str, enum.Enum):
    PERCENTAGE = "percentage"
    FIXED_AMOUNT = "fixed_amount"
    FREE_SHIPPING = "free_shipping"
    BUY_X_GET_Y = "buy_x_get_y"


class DiscountTarget(str, enum.Enum):
    ALL = "all"
    SPECIFIC_PRODUCTS = "specific_products"
    SPECIFIC_COLLECTIONS = "specific_collections"


class Discount(Base):
    __tablename__ = "discounts"

    id = Column(Integer, primary_key=True, index=True)
    code = Column(String(100), unique=True, index=True, nullable=False)
    title = Column(String(255))
    type = Column(Enum(DiscountType), nullable=False)
    value = Column(Float, nullable=False)  # % or fixed amount
    target = Column(Enum(DiscountTarget), default=DiscountTarget.ALL)
    target_ids = Column(JSON, default=list)  # product/collection ids

    # Conditions
    min_purchase_amount = Column(Float, default=0)
    min_quantity = Column(Integer, default=0)
    usage_limit = Column(Integer)            # total uses allowed
    usage_limit_per_customer = Column(Integer, default=1)
    usage_count = Column(Integer, default=0)

    is_active = Column(Boolean, default=True)
    once_per_customer = Column(Boolean, default=False)

    starts_at = Column(DateTime(timezone=True))
    ends_at = Column(DateTime(timezone=True))
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    usages = relationship("DiscountUsage", back_populates="discount")


class DiscountUsage(Base):
    __tablename__ = "discount_usages"

    id = Column(Integer, primary_key=True, index=True)
    discount_id = Column(Integer, ForeignKey("discounts.id", ondelete="CASCADE"), nullable=False)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    order_id = Column(Integer, ForeignKey("orders.id"), nullable=True)
    used_at = Column(DateTime(timezone=True), server_default=func.now())

    discount = relationship("Discount", back_populates="usages")
