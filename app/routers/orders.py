from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app.dependencies import get_current_active_user, get_admin_user
from app.models.user import User, Address
from app.models.order import Order, OrderItem, OrderStatus
from app.models.cart import CartItem
from app.schemas.order import OrderCreate, OrderUpdate, OrderOut
from app.utils.helpers import generate_order_number, calculate_tax, calculate_shipping
from app.utils.pagination import paginate, PageParams, PagedResponse

router = APIRouter()


@router.post("", response_model=OrderOut, status_code=201)
def create_order(data: OrderCreate, db: Session = Depends(get_db),
                 current_user: User = Depends(get_current_active_user)):
    cart = current_user.cart
    if not cart or not cart.items:
        raise HTTPException(status_code=400, detail="Cart is empty")

    ship_addr = db.query(Address).filter(
        Address.id == data.shipping_address_id, Address.user_id == current_user.id
    ).first()
    if not ship_addr:
        raise HTTPException(status_code=404, detail="Shipping address not found")

    subtotal = cart.subtotal
    shipping = calculate_shipping(subtotal)
    tax = calculate_tax(subtotal)
    total = round(subtotal + shipping + tax, 2)

    order = Order(
        order_number=generate_order_number(),
        customer_id=current_user.id,
        subtotal=subtotal,
        shipping_amount=shipping,
        tax_amount=tax,
        total_amount=total,
        shipping_address={
            "first_name": ship_addr.first_name, "last_name": ship_addr.last_name,
            "address1": ship_addr.address1, "address2": ship_addr.address2,
            "city": ship_addr.city, "country": ship_addr.country,
            "zip": ship_addr.zip, "phone": ship_addr.phone,
        },
        billing_address=None,
        shipping_method=data.shipping_method,
        customer_note=data.customer_note,
        discount_code=data.discount_code,
    )
    db.add(order)
    db.flush()

    for ci in cart.items:
        oi = OrderItem(
            order_id=order.id,
            product_id=ci.product_id,
            variant_id=ci.variant_id,
            product_title=ci.product.title,
            variant_title=ci.variant.title if ci.variant else None,
            sku=ci.variant.sku if ci.variant else None,
            image_url=ci.product.images[0].src if ci.product.images else None,
            quantity=ci.quantity,
            unit_price=ci.unit_price,
            total_price=ci.total_price,
        )
        db.add(oi)

    # Clear cart
    for ci in cart.items:
        db.delete(ci)

    db.commit()
    db.refresh(order)
    return order


@router.get("/me", response_model=PagedResponse[OrderOut])
def my_orders(page: int = 1, size: int = 10, db: Session = Depends(get_db),
              current_user: User = Depends(get_current_active_user)):
    q = db.query(Order).filter(Order.customer_id == current_user.id)          .order_by(Order.created_at.desc())
    return paginate(q, PageParams(page=page, size=size))


@router.get("/{order_id}", response_model=OrderOut)
def get_order(order_id: int, db: Session = Depends(get_db),
              current_user: User = Depends(get_current_active_user)):
    o = db.query(Order).filter(Order.id == order_id).first()
    if not o:
        raise HTTPException(status_code=404, detail="Order not found")
    if o.customer_id != current_user.id and current_user.role.value not in ("admin","staff"):
        raise HTTPException(status_code=403, detail="Forbidden")
    return o


@router.put("/{order_id}", response_model=OrderOut)
def update_order(order_id: int, data: OrderUpdate, db: Session = Depends(get_db),
                 _: object = Depends(get_admin_user)):
    o = db.query(Order).filter(Order.id == order_id).first()
    if not o:
        raise HTTPException(status_code=404, detail="Order not found")
    for k, v in data.model_dump(exclude_unset=True).items():
        setattr(o, k, v)
    db.commit()
    db.refresh(o)
    return o


@router.post("/{order_id}/cancel", response_model=OrderOut)
def cancel_order(order_id: int, db: Session = Depends(get_db),
                 current_user: User = Depends(get_current_active_user)):
    o = db.query(Order).filter(Order.id == order_id).first()
    if not o:
        raise HTTPException(status_code=404, detail="Order not found")
    if o.customer_id != current_user.id:
        raise HTTPException(status_code=403, detail="Forbidden")
    if o.status not in (OrderStatus.PENDING, OrderStatus.CONFIRMED):
        raise HTTPException(status_code=400, detail="Order cannot be cancelled")
    o.status = OrderStatus.CANCELLED
    db.commit()
    db.refresh(o)
    return o
