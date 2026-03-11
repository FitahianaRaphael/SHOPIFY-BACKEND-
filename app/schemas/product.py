from pydantic import BaseModel
from typing import Optional, List, Any
from datetime import datetime
from app.models.product import ProductStatus


class ProductImageOut(BaseModel):
    id: int
    src: str
    alt: Optional[str] = None
    position: int
    model_config = {"from_attributes": True}


class InventoryBase(BaseModel):
    quantity: int = 0
    track_inventory: bool = True
    allow_backorder: bool = False


class InventoryOut(InventoryBase):
    id: int
    reserved_quantity: int
    model_config = {"from_attributes": True}


class VariantBase(BaseModel):
    title: str
    sku: Optional[str] = None
    price: float
    compare_at_price: Optional[float] = None
    option1: Optional[str] = None
    option2: Optional[str] = None
    option3: Optional[str] = None
    weight: Optional[float] = None
    weight_unit: str = "kg"
    taxable: bool = True
    requires_shipping: bool = True


class VariantCreate(VariantBase):
    inventory: Optional[InventoryBase] = None


class VariantOut(VariantBase):
    id: int
    product_id: int
    barcode: Optional[str] = None
    available_quantity: int
    inventory: Optional[InventoryOut] = None
    model_config = {"from_attributes": True}


class ProductBase(BaseModel):
    title: str
    description: Optional[str] = None
    body_html: Optional[str] = None
    vendor: Optional[str] = None
    product_type: Optional[str] = None
    status: ProductStatus = ProductStatus.DRAFT
    tags: List[str] = []
    seo_title: Optional[str] = None
    seo_description: Optional[str] = None
    category_id: Optional[int] = None


class ProductCreate(ProductBase):
    variants: List[VariantCreate] = []


class ProductUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    body_html: Optional[str] = None
    vendor: Optional[str] = None
    product_type: Optional[str] = None
    status: Optional[ProductStatus] = None
    tags: Optional[List[str]] = None
    seo_title: Optional[str] = None
    seo_description: Optional[str] = None
    category_id: Optional[int] = None


class ProductOut(ProductBase):
    id: int
    slug: str
    price: float
    avg_rating: float
    variants: List[VariantOut] = []
    images: List[ProductImageOut] = []
    created_at: datetime
    updated_at: Optional[datetime] = None
    model_config = {"from_attributes": True}


class ProductListOut(BaseModel):
    id: int
    title: str
    slug: str
    price: float
    status: ProductStatus
    avg_rating: float
    images: List[ProductImageOut] = []
    created_at: datetime
    model_config = {"from_attributes": True}
