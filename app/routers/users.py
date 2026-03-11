from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.dependencies import get_current_active_user
from app.models.user import User, Address
from app.schemas.user import UserOut, UserUpdate, AddressCreate, AddressOut, ChangePasswordRequest
from app.utils.security import verify_password, hash_password

router = APIRouter()


@router.get("/me", response_model=UserOut)
def get_me(current_user: User = Depends(get_current_active_user)):
    return current_user


@router.put("/me", response_model=UserOut)
def update_me(data: UserUpdate, db: Session = Depends(get_db),
              current_user: User = Depends(get_current_active_user)):
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(current_user, field, value)
    db.commit()
    db.refresh(current_user)
    return current_user


@router.put("/me/password")
def change_password(data: ChangePasswordRequest, db: Session = Depends(get_db),
                    current_user: User = Depends(get_current_active_user)):
    if not verify_password(data.current_password, current_user.hashed_password):
        raise HTTPException(status_code=400, detail="Current password is incorrect")
    current_user.hashed_password = hash_password(data.new_password)
    db.commit()
    return {"message": "Password updated successfully"}


@router.get("/me/addresses", response_model=list[AddressOut])
def get_addresses(current_user: User = Depends(get_current_active_user)):
    return current_user.addresses


@router.post("/me/addresses", response_model=AddressOut, status_code=201)
def add_address(data: AddressCreate, db: Session = Depends(get_db),
                current_user: User = Depends(get_current_active_user)):
    if data.is_default:
        for addr in current_user.addresses:
            addr.is_default = False
    address = Address(user_id=current_user.id, **data.model_dump())
    db.add(address)
    db.commit()
    db.refresh(address)
    return address


@router.delete("/me/addresses/{address_id}")
def delete_address(address_id: int, db: Session = Depends(get_db),
                   current_user: User = Depends(get_current_active_user)):
    addr = db.query(Address).filter(
        Address.id == address_id, Address.user_id == current_user.id
    ).first()
    if not addr:
        raise HTTPException(status_code=404, detail="Address not found")
    db.delete(addr)
    db.commit()
    return {"message": "Address deleted"}
