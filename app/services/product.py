from sqlalchemy.orm import Session
from fastapi import HTTPException
from app.models.product import Product, ProductVariant, Inventory
from app.schemas.product import ProductCreate, ProductUpdate
from app.utils.helpers import make_slug


def create_product(db: Session, data: ProductCreate) -> Product:
    slug = make_slug(data.title, db, Product)
    product = Product(
        title=data.title, slug=slug,
        description=data.description, body_html=data.body_html,
        vendor=data.vendor, product_type=data.product_type,
        status=data.status, tags=data.tags,
        seo_title=data.seo_title, seo_description=data.seo_description,
        category_id=data.category_id,
    )
    db.add(product)
    db.flush()

    for v in data.variants:
        variant = ProductVariant(
            product_id=product.id, title=v.title, sku=v.sku,
            price=v.price, compare_at_price=v.compare_at_price,
            option1=v.option1, option2=v.option2, option3=v.option3,
            weight=v.weight, weight_unit=v.weight_unit,
            taxable=v.taxable, requires_shipping=v.requires_shipping,
        )
        db.add(variant)
        db.flush()

        inv_data = v.inventory
        inventory = Inventory(
            variant_id=variant.id,
            quantity=inv_data.quantity if inv_data else 0,
            track_inventory=inv_data.track_inventory if inv_data else True,
            allow_backorder=inv_data.allow_backorder if inv_data else False,
        )
        db.add(inventory)

    db.commit()
    db.refresh(product)
    return product


def update_product(db: Session, product_id: int, data: ProductUpdate) -> Product:
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(product, field, value)
    db.commit()
    db.refresh(product)
    return product


def delete_product(db: Session, product_id: int) -> None:
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    db.delete(product)
    db.commit()
