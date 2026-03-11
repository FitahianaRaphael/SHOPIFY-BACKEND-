import random
import string
from datetime import datetime
from slugify import slugify
from sqlalchemy.orm import Session


def generate_order_number() -> str:
    ts = datetime.now().strftime("%Y%m%d")
    rand = "".join(random.choices(string.digits, k=5))
    return f"ORD-{ts}-{rand}"


def make_slug(text: str, db: Session, model, field: str = "slug") -> str:
    base = slugify(text)
    slug = base
    counter = 1
    while db.query(model).filter(getattr(model, field) == slug).first():
        slug = f"{base}-{counter}"
        counter += 1
    return slug


def calculate_tax(amount: float, tax_rate: float = 0.20) -> float:
    return round(amount * tax_rate, 2)


def calculate_shipping(subtotal: float) -> float:
    if subtotal >= 50:
        return 0.0
    return 4.99
