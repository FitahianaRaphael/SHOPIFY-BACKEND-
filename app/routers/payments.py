from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session
from app.database import get_db
from app.dependencies import get_current_active_user
from app.models.user import User
from app.models.order import Order, PaymentStatus
from app.services.payment import create_payment_intent, confirm_payment_intent

router = APIRouter()


class CheckoutRequest(BaseModel):
    order_id: int


class CheckoutResponse(BaseModel):
    client_secret: str
    payment_intent_id: str
    amount: int
    currency: str


@router.post("/checkout", response_model=CheckoutResponse)
def checkout(data: CheckoutRequest, db: Session = Depends(get_db),
             current_user: User = Depends(get_current_active_user)):
    order = db.query(Order).filter(
        Order.id == data.order_id, Order.customer_id == current_user.id
    ).first()
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    if order.payment_status == PaymentStatus.PAID:
        raise HTTPException(status_code=400, detail="Order already paid")

    amount_cents = int(order.total_amount * 100)
    intent = create_payment_intent(
        amount_cents=amount_cents,
        currency=order.currency.lower(),
        metadata={"order_id": str(order.id), "order_number": order.order_number}
    )
    order.stripe_payment_intent_id = intent.id
    db.commit()

    return CheckoutResponse(
        client_secret=intent.client_secret,
        payment_intent_id=intent.id,
        amount=amount_cents,
        currency=order.currency,
    )


@router.post("/confirm/{payment_intent_id}")
def confirm_payment(payment_intent_id: str, db: Session = Depends(get_db),
                    current_user: User = Depends(get_current_active_user)):
    intent = confirm_payment_intent(payment_intent_id)
    if intent.status == "succeeded":
        order = db.query(Order).filter(
            Order.stripe_payment_intent_id == payment_intent_id
        ).first()
        if order:
            order.payment_status = PaymentStatus.PAID
            from app.models.order import OrderStatus
            order.status = OrderStatus.CONFIRMED
            if intent.latest_charge:
                order.stripe_charge_id = intent.latest_charge
            db.commit()
    return {"status": intent.status}
