from pydantic import BaseModel
from typing import Optional
from datetime import date

class EmployeeFamilyBase(BaseModel):
    user_id: int
    relation: Optional[str] = None
    full_name: Optional[str] = None
    dob: Optional[date] = None
    document: Optional[str] = None

class EmployeeFamilyUpdate(EmployeeFamilyBase):
    ef_id: int

class EmployeeFamilyResponse(EmployeeFamilyUpdate):
    pass
