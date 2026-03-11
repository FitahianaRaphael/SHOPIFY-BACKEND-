from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.dependencies import get_current_active_user
from app.models.user import User
from app.models.cart import Cart, CartItem
from app.models.product import Product, ProductVariant
from app.schemas.cart import CartItemCreate, CartItemUpdate, CartOut, ApplyDiscountRequest

router = APIRouter()


def get_or_create_cart(user: User, db: Session) -> Cart:
    if not user.cart:
        cart = Cart(user_id=user.id)
        db.add(cart)
        db.commit()
        db.refresh(cart)
        return cart
    return user.cart


@router.get("", response_model=CartOut)
def get_cart(db: Session = Depends(get_db),
             current_user: User = Depends(get_current_active_user)):
    return get_or_create_cart(current_user, db)


@router.post("/items", response_model=CartOut, status_code=201)
def add_item(data: CartItemCreate, db: Session = Depends(get_db),
             current_user: User = Depends(get_current_active_user)):
    cart = get_or_create_cart(current_user, db)
    product = db.query(Product).filter(Product.id == data.product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")

    unit_price = product.price
    if data.variant_id:
        variant = db.query(ProductVariant).filter(
            ProductVariant.id == data.variant_id,
            ProductVariant.product_id == product.id
        ).first()
        if not variant:
            raise HTTPException(status_code=404, detail="Variant not found")
        unit_price = variant.price
        if variant.available_quantity < data.quantity:
            raise HTTPException(status_code=400, detail="Insufficient stock")

    existing = next((i for i in cart.items
                     if i.product_id == data.product_id and i.variant_id == data.variant_id), None)
    if existing:
        existing.quantity += data.quantity
    else:
        item = CartItem(cart_id=cart.id, product_id=data.product_id,
                        variant_id=data.variant_id, quantity=data.quantity,
                        unit_price=unit_price)
        db.add(item)
    db.commit()
    db.refresh(cart)
    return cart


@router.put("/items/{item_id}", response_model=CartOut)
def update_item(item_id: int, data: CartItemUpdate, db: Session = Depends(get_db),
                current_user: User = Depends(get_current_active_user)):
    cart = get_or_create_cart(current_user, db)
    item = db.query(CartItem).filter(CartItem.id == item_id,
                                     CartItem.cart_id == cart.id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Item not found")
    item.quantity = data.quantity
    db.commit()
    db.refresh(cart)
    return cart


@router.delete("/items/{item_id}", response_model=CartOut)
def remove_item(item_id: int, db: Session = Depends(get_db),
                current_user: User = Depends(get_current_active_user)):
    cart = get_or_create_cart(current_user, db)
    item = db.query(CartItem).filter(CartItem.id == item_id,
                                     CartItem.cart_id == cart.id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Item not found")
    db.delete(item)
    db.commit()
    db.refresh(cart)
    return cart


@router.delete("", status_code=204)
def clear_cart(db: Session = Depends(get_db),
               current_user: User = Depends(get_current_active_user)):
    cart = get_or_create_cart(current_user, db)
    for item in cart.items:
        db.delete(item)
    db.commit()
