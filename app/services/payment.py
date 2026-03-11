import stripe
from fastapi import HTTPException
from app.config import settings

stripe.api_key = settings.STRIPE_SECRET_KEY


def create_payment_intent(amount_cents: int, currency: str = "eur",
                           metadata: dict = None) -> stripe.PaymentIntent:
    try:
        return stripe.PaymentIntent.create(
            amount=amount_cents,
            currency=currency,
            metadata=metadata or {},
            automatic_payment_methods={"enabled": True},
        )
    except stripe.StripeError as e:
        raise HTTPException(status_code=400, detail=str(e))


def confirm_payment_intent(payment_intent_id: str) -> stripe.PaymentIntent:
    try:
        return stripe.PaymentIntent.retrieve(payment_intent_id)
    except stripe.StripeError as e:
        raise HTTPException(status_code=400, detail=str(e))


def create_refund(charge_id: str, amount_cents: int = None) -> stripe.Refund:
    try:
        params = {"charge": charge_id}
        if amount_cents:
            params["amount"] = amount_cents
        return stripe.Refund.create(**params)
    except stripe.StripeError as e:
        raise HTTPException(status_code=400, detail=str(e))


def create_customer(email: str, name: str = None) -> stripe.Customer:
    try:
        return stripe.Customer.create(email=email, name=name)
    except stripe.StripeError as e:
        raise HTTPException(status_code=400, detail=str(e))


def construct_webhook_event(payload: bytes, sig_header: str) -> stripe.Event:
    try:
        return stripe.Webhook.construct_event(
            payload, sig_header, settings.STRIPE_WEBHOOK_SECRET
        )
    except (stripe.SignatureVerificationError, ValueError) as e:
        raise HTTPException(status_code=400, detail=str(e))
