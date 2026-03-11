import enum
from sqlalchemy import (Column, Integer, String, Boolean, DateTime, Enum,
                        ForeignKey, Float, Text, JSON)
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base


class ProductStatus(str, enum.Enum):
    ACTIVE = "active"
    DRAFT = "draft"
    ARCHIVED = "archived"


class Product(Base):
    __tablename__ = "products"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(255), nullable=False, index=True)
    slug = Column(String(300), unique=True, index=True, nullable=False)
    description = Column(Text)
    body_html = Column(Text)
    vendor = Column(String(200))
    product_type = Column(String(100))
    status = Column(Enum(ProductStatus), default=ProductStatus.DRAFT)
    tags = Column(JSON, default=list)
    seo_title = Column(String(255))
    seo_description = Column(String(500))
    category_id = Column(Integer, ForeignKey("categories.id"), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    category = relationship("Category", back_populates="products")
    variants = relationship("ProductVariant", back_populates="product", cascade="all, delete-orphan")
    images = relationship("ProductImage", back_populates="product", cascade="all, delete-orphan",
                          order_by="ProductImage.position")
    reviews = relationship("Review", back_populates="product")

    @property
    def price(self) -> float:
        if self.variants:
            return min(v.price for v in self.variants)
        return 0.0

    @property
    def avg_rating(self) -> float:
        if not self.reviews:
            return 0.0
        return round(sum(r.rating for r in self.reviews) / len(self.reviews), 1)


class ProductVariant(Base):
    __tablename__ = "product_variants"

    id = Column(Integer, primary_key=True, index=True)
    product_id = Column(Integer, ForeignKey("products.id", ondelete="CASCADE"), nullable=False)
    title = Column(String(255), nullable=False)  # e.g. "Red / XL"
    sku = Column(String(100), unique=True, index=True)
    barcode = Column(String(100))
    price = Column(Float, nullable=False)
    compare_at_price = Column(Float)
    cost_per_item = Column(Float)
    weight = Column(Float)
    weight_unit = Column(String(10), default="kg")
    option1 = Column(String(100))  # e.g. Color
    option2 = Column(String(100))  # e.g. Size
    option3 = Column(String(100))
    taxable = Column(Boolean, default=True)
    requires_shipping = Column(Boolean, default=True)
    image_id = Column(Integer, ForeignKey("product_images.id"), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    product = relationship("Product", back_populates="variants")
    inventory = relationship("Inventory", back_populates="variant", uselist=False,
                             cascade="all, delete-orphan")

    @property
    def available_quantity(self) -> int:
        return self.inventory.quantity if self.inventory else 0


class ProductImage(Base):
    __tablename__ = "product_images"

    id = Column(Integer, primary_key=True, index=True)
    product_id = Column(Integer, ForeignKey("products.id", ondelete="CASCADE"), nullable=False)
    src = Column(String(500), nullable=False)
    alt = Column(String(255))
    position = Column(Integer, default=0)
    width = Column(Integer)
    height = Column(Integer)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    product = relationship("Product", back_populates="images")


class Inventory(Base):
    __tablename__ = "inventories"

    id = Column(Integer, primary_key=True, index=True)
    variant_id = Column(Integer, ForeignKey("product_variants.id", ondelete="CASCADE"),
                        unique=True, nullable=False)
    quantity = Column(Integer, default=0, nullable=False)
    reserved_quantity = Column(Integer, default=0)
    track_inventory = Column(Boolean, default=True)
    allow_backorder = Column(Boolean, default=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    variant = relationship("ProductVariant", back_populates="inventory")
