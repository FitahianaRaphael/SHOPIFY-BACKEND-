from fastapi import APIRouter, Request, HTTPException, Header
from sqlalchemy.orm import Session
from fastapi import Depends
from app.database import get_db
from app.models.order import Order, PaymentStatus, OrderStatus
from app.services.payment import construct_webhook_event
from app.services.email import send_order_confirmation
import logging

router = APIRouter()
logger = logging.getLogger(__name__)


@router.post("/stripe")
async def stripe_webhook(
    request: Request,
    stripe_signature: str = Header(None),
    db: Session = Depends(get_db)
):
    payload = await request.body()
    event = construct_webhook_event(payload, stripe_signature)

    if event.type == "payment_intent.succeeded":
        pi = event.data.object
        order = db.query(Order).filter(
            Order.stripe_payment_intent_id == pi.id
        ).first()
        if order:
            order.payment_status = PaymentStatus.PAID
            order.status = OrderStatus.CONFIRMED
            order.stripe_charge_id = pi.latest_charge
            db.commit()
            send_order_confirmation(
                order.customer.email, order.order_number, order.total_amount
            )
            logger.info(f"Order {order.order_number} marked as paid")

    elif event.type == "payment_intent.payment_failed":
        pi = event.data.object
        logger.warning(f"Payment failed for PaymentIntent {pi.id}")

    elif event.type == "charge.refunded":
        charge = event.data.object
        order = db.query(Order).filter(
            Order.stripe_charge_id == charge.id
        ).first()
        if order:
            order.payment_status = PaymentStatus.REFUNDED
            order.status = OrderStatus.REFUNDED
            db.commit()

    return {"received": True}
