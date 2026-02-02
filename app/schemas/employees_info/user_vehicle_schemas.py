from pydantic import BaseModel
from typing import Optional
from datetime import date, datetime

from sqlalchemy import Text


# -------------------------
# Base Schema
# -------------------------
class UserVehicleBase(BaseModel):
    vehicle_type: Optional[str]
    vehicle_make: Optional[str]
    vehicle_model: Optional[str]
    color: Optional[str]
    fuel_type: Optional[str]
    vehicle_registration_no: Optional[str]
    rc_expiry_date: Optional[date]
    insurance_provider: Optional[str]
    insurance_policy_number: Optional[str]
    insurance_expiry_date: Optional[date]
    puc_expiry_date: Optional[date]
    status:Optional[str]
    document_upload: Optional[str]  


# -------------------------
# Create
# -------------------------
class UserVehicleCreate(UserVehicleBase):
    user_id: int


# -------------------------
# Update
# -------------------------
class UserVehicleUpdate(UserVehicleBase):
    pass


# -------------------------
# Response
# -------------------------
class UserVehicleResponse(UserVehicleBase):
    id: int
    user_id: int
    created_date: date
    modified_date: Optional[date]

    class Config:
        orm_mode = True


# -------------------------
# History Response
# -------------------------
class UserVehicleHistoryResponse(UserVehicleBase):
    history_id: int
    user_id: int
    history_created_at: datetime

    class Config:
        orm_mode = True