from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List
from app.database import get_db
from app.dependencies import get_admin_user
from app.models.user import User, UserRole
from app.models.order import Order, OrderStatus
from app.models.product import Product
from app.models.review import Review
from app.schemas.user import UserOut
from pydantic import BaseModel

router = APIRouter()


class DashboardStats(BaseModel):
    total_users: int
    total_orders: int
    total_products: int
    total_revenue: float
    pending_orders: int
    pending_reviews: int


@router.get("/dashboard", response_model=DashboardStats)
def dashboard(db: Session = Depends(get_db), _: object = Depends(get_admin_user)):
    total_users = db.query(func.count(User.id)).scalar()
    total_orders = db.query(func.count(Order.id)).scalar()
    total_products = db.query(func.count(Product.id)).scalar()
    total_revenue = db.query(func.sum(Order.total_amount)).filter(
        Order.payment_status == "paid"
    ).scalar() or 0
    pending_orders = db.query(func.count(Order.id)).filter(
        Order.status == OrderStatus.PENDING
    ).scalar()
    pending_reviews = db.query(func.count(Review.id)).filter(
        Review.is_published == False
    ).scalar()
    return DashboardStats(
        total_users=total_users, total_orders=total_orders,
        total_products=total_products, total_revenue=round(total_revenue, 2),
        pending_orders=pending_orders, pending_reviews=pending_reviews,
    )


@router.get("/users", response_model=List[UserOut])
def list_users(skip: int = 0, limit: int = 50,
               db: Session = Depends(get_db), _: object = Depends(get_admin_user)):
    return db.query(User).offset(skip).limit(limit).all()


@router.put("/users/{user_id}/role")
def change_role(user_id: int, role: UserRole,
                db: Session = Depends(get_db), _: object = Depends(get_admin_user)):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    user.role = role
    db.commit()
    return {"message": f"Role updated to {role}"}


@router.put("/users/{user_id}/toggle-active")
def toggle_active(user_id: int, db: Session = Depends(get_db),
                  _: object = Depends(get_admin_user)):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    user.is_active = not user.is_active
    db.commit()
    return {"is_active": user.is_active}


@router.get("/orders", response_model=List[dict])
def list_all_orders(skip: int = 0, limit: int = 50,
                    db: Session = Depends(get_db), _: object = Depends(get_admin_user)):
    orders = db.query(Order).order_by(Order.created_at.desc()).offset(skip).limit(limit).all()
    return [{"id": o.id, "order_number": o.order_number, "status": o.status,
             "total": o.total_amount, "customer_id": o.customer_id,
             "created_at": str(o.created_at)} for o in orders]
