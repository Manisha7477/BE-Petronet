from sqlalchemy import text
from sqlalchemy.orm import Session

from app.models.leave.leave_balance import LeaveBalance
from app.schemas.leave.analytics_shema import LeaveBalanceCreate, LeaveBalanceUpdate
 
from datetime import date, timedelta


def get_all_leave_balances(db: Session):
    return db.query(LeaveBalance).all()
 
def get_leave_balance_by_id(db: Session, balance_id: int):
    return db.query(LeaveBalance).filter(LeaveBalance.balance_id == balance_id).first()
 
def create_leave_balance(db: Session, data: LeaveBalanceCreate):
    obj = LeaveBalance(**data.dict())
    db.add(obj)
    db.commit()
    db.refresh(obj)
    return obj
 
def update_leave_balance(db: Session, balance_id: int, data: LeaveBalanceUpdate):
    obj = db.query(LeaveBalance).filter(LeaveBalance.balance_id == balance_id).first()
    if not obj:
        return None
    for key, value in data.dict(exclude_unset=True).items():
        setattr(obj, key, value)
    db.commit()
    db.refresh(obj)
    return obj
 
def delete_leave_balance(db: Session, balance_id: int):
    obj = db.query(LeaveBalance).filter(LeaveBalance.balance_id == balance_id).first()
    if obj:
        db.delete(obj)
        db.commit()
        return True
    return False