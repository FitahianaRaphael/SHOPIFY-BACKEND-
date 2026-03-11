from fastapi import APIRouter, Depends, Query, UploadFile, File, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
from app.database import get_db
from app.dependencies import get_admin_user
from app.models.product import Product, ProductImage, ProductStatus
from app.schemas.product import ProductCreate, ProductUpdate, ProductOut, ProductListOut
from app.services.product import create_product, update_product, delete_product
from app.utils.pagination import paginate, PageParams, PagedResponse

router = APIRouter()


@router.get("", response_model=PagedResponse[ProductListOut])
def list_products(
    page: int = 1, size: int = 20,
    category_id: Optional[int] = None,
    status: Optional[ProductStatus] = ProductStatus.ACTIVE,
    search: Optional[str] = None,
    min_price: Optional[float] = None,
    max_price: Optional[float] = None,
    sort: str = "created_at",
    order: str = "desc",
    db: Session = Depends(get_db)
):
    q = db.query(Product)
    if status:
        q = q.filter(Product.status == status)
    if category_id:
        q = q.filter(Product.category_id == category_id)
    if search:
        q = q.filter(Product.title.ilike(f"%{search}%"))
    sort_col = getattr(Product, sort, Product.created_at)
    q = q.order_by(sort_col.desc() if order == "desc" else sort_col.asc())
    return paginate(q, PageParams(page=page, size=size))


@router.get("/{product_id}", response_model=ProductOut)
def get_product(product_id: int, db: Session = Depends(get_db)):
    p = db.query(Product).filter(Product.id == product_id).first()
    if not p:
        raise HTTPException(status_code=404, detail="Product not found")
    return p


@router.get("/slug/{slug}", response_model=ProductOut)
def get_product_by_slug(slug: str, db: Session = Depends(get_db)):
    p = db.query(Product).filter(Product.slug == slug).first()
    if not p:
        raise HTTPException(status_code=404, detail="Product not found")
    return p


@router.post("", response_model=ProductOut, status_code=201)
def create(data: ProductCreate, db: Session = Depends(get_db),
           _: object = Depends(get_admin_user)):
    return create_product(db, data)


@router.put("/{product_id}", response_model=ProductOut)
def update(product_id: int, data: ProductUpdate, db: Session = Depends(get_db),
           _: object = Depends(get_admin_user)):
    return update_product(db, product_id, data)


@router.delete("/{product_id}", status_code=204)
def delete(product_id: int, db: Session = Depends(get_db),
           _: object = Depends(get_admin_user)):
    delete_product(db, product_id)
