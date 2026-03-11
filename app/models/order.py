import enum
from sqlalchemy import (Column, Integer, String, Float, Boolean, DateTime,
                        Enum, ForeignKey, JSON, Text)
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base


class OrderStatus(str, enum.Enum):
    PENDING = "pending"
    CONFIRMED = "confirmed"
    PROCESSING = "processing"
    SHIPPED = "shipped"
    DELIVERED = "delivered"
    CANCELLED = "cancelled"
    REFUNDED = "refunded"


class PaymentStatus(str, enum.Enum):
    PENDING = "pending"
    PAID = "paid"
    PARTIALLY_PAID = "partially_paid"
    REFUNDED = "refunded"
    VOIDED = "voided"


class FulfillmentStatus(str, enum.Enum):
    UNFULFILLED = "unfulfilled"
    PARTIAL = "partial"
    FULFILLED = "fulfilled"
    RESTOCKED = "restocked"


class Order(Base):
    __tablename__ = "orders"

    id = Column(Integer, primary_key=True, index=True)
    order_number = Column(String(50), unique=True, index=True, nullable=False)
    customer_id = Column(Integer, ForeignKey("users.id"), nullable=False)

    # Status
    status = Column(Enum(OrderStatus), default=OrderStatus.PENDING)
    payment_status = Column(Enum(PaymentStatus), default=PaymentStatus.PENDING)
    fulfillment_status = Column(Enum(FulfillmentStatus), default=FulfillmentStatus.UNFULFILLED)

    # Pricing
    subtotal = Column(Float, nullable=False, default=0)
    discount_amount = Column(Float, default=0)
    shipping_amount = Column(Float, default=0)
    tax_amount = Column(Float, default=0)
    total_amount = Column(Float, nullable=False, default=0)
    currency = Column(String(10), default="EUR")

    # Addresses (JSON snapshot)
    shipping_address = Column(JSON)
    billing_address = Column(JSON)

    # Payment
    payment_method = Column(String(50))
    stripe_payment_intent_id = Column(String(200))
    stripe_charge_id = Column(String(200))

    # Shipping
    shipping_method = Column(String(100))
    tracking_number = Column(String(200))
    tracking_url = Column(String(500))

    # Discount
    discount_code = Column(String(100))

    # Notes
    customer_note = Column(Text)
    internal_note = Column(Text)
    tags = Column(JSON, default=list)

    cancelled_at = Column(DateTime(timezone=True))
    cancel_reason = Column(String(255))

    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    customer = relationship("User", back_populates="orders")
    items = relationship("OrderItem", back_populates="order", cascade="all, delete-orphan")


class OrderItem(Base):
    __tablename__ = "order_items"

    id = Column(Integer, primary_key=True, index=True)
    order_id = Column(Integer, ForeignKey("orders.id", ondelete="CASCADE"), nullable=False)
    product_id = Column(Integer, ForeignKey("products.id"), nullable=False)
    variant_id = Column(Integer, ForeignKey("product_variants.id"), nullable=True)

    # Snapshot at purchase time
    product_title = Column(String(255), nullable=False)
    variant_title = Column(String(255))
    sku = Column(String(100))
    image_url = Column(String(500))

    quantity = Column(Integer, nullable=False, default=1)
    unit_price = Column(Float, nullable=False)
    total_price = Column(Float, nullable=False)
    tax_rate = Column(Float, default=0)
    tax_amount = Column(Float, default=0)

    requires_shipping = Column(Boolean, default=True)
    fulfillment_status = Column(Enum(FulfillmentStatus), default=FulfillmentStatus.UNFULFILLED)

    order = relationship("Order", back_populates="items")
    product = relationship("Product")
    variant = relationship("ProductVariant")
