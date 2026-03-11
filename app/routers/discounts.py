from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from datetime import datetime, timezone
from typing import List
from app.database import get_db
from app.dependencies import get_current_active_user, get_admin_user
from app.models.user import User
from app.models.discount import Discount, DiscountUsage, DiscountType
from app.models.cart import Cart
from app.schemas.discount import DiscountCreate, DiscountOut, DiscountApplyResult

router = APIRouter()


@router.get("", response_model=List[DiscountOut])
def list_discounts(db: Session = Depends(get_db), _: object = Depends(get_admin_user)):
    return db.query(Discount).order_by(Discount.created_at.desc()).all()


@router.post("", response_model=DiscountOut, status_code=201)
def create_discount(data: DiscountCreate, db: Session = Depends(get_db),
                    _: object = Depends(get_admin_user)):
    if db.query(Discount).filter(Discount.code == data.code.upper()).first():
        raise HTTPException(status_code=400, detail="Discount code already exists")
    discount = Discount(code=data.code.upper(), **{k: v for k, v in data.model_dump().items() if k != "code"})
    db.add(discount)
    db.commit()
    db.refresh(discount)
    return discount


@router.post("/apply", response_model=DiscountApplyResult)
def apply_discount(code: str, db: Session = Depends(get_db),
                   current_user: User = Depends(get_current_active_user)):
    discount = db.query(Discount).filter(
        Discount.code == code.upper(), Discount.is_active == True
    ).first()
    if not discount:
        return DiscountApplyResult(valid=False, discount_amount=0, message="Invalid code")

    now = datetime.now(timezone.utc)
    if discount.starts_at and now < discount.starts_at:
        return DiscountApplyResult(valid=False, discount_amount=0, message="Code not yet active")
    if discount.ends_at and now > discount.ends_at:
        return DiscountApplyResult(valid=False, discount_amount=0, message="Code expired")
    if discount.usage_limit and discount.usage_count >= discount.usage_limit:
        return DiscountApplyResult(valid=False, discount_amount=0, message="Usage limit reached")

    cart = current_user.cart
    if not cart:
        return DiscountApplyResult(valid=False, discount_amount=0, message="Cart is empty")

    subtotal = cart.subtotal
    if subtotal < discount.min_purchase_amount:
        return DiscountApplyResult(
            valid=False, discount_amount=0,
            message=f"Min purchase of {discount.min_purchase_amount}€ required"
        )

    if discount.type == DiscountType.PERCENTAGE:
        amount = round(subtotal * discount.value / 100, 2)
    elif discount.type == DiscountType.FIXED_AMOUNT:
        amount = min(discount.value, subtotal)
    else:
        amount = 0.0

    cart.discount_code = code.upper()
    db.commit()
    return DiscountApplyResult(valid=True, discount_amount=amount,
                                message=f"Code applied: -{amount}€")
