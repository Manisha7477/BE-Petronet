from pydantic import BaseModel
from datetime import datetime


# ===========================
# BASE MODEL (shared fields)
# ===========================
class UserEducationBase(BaseModel):
    qualification: str | None = None
    year_of_completion: int | None = None
    education_document: str | None = None


# ===========================
# CREATE MODEL
# ===========================
class UserEducationCreate(UserEducationBase):
    # ONLY user_id is required
    user_id: int


# ===========================
# UPDATE MODEL
# ===========================
class UserEducationUpdate(BaseModel):
    # user_id cannot change OR you can allow it if needed
    qualification: str | None = None
    year_of_completion: int | None = None
    education_document: str | None = None


# ===========================
# OUTPUT MODEL
# ===========================
class UserEducationOut(UserEducationBase):
    education_id: int
    user_id: int
    created_at: datetime | None   # ❗ allow nullable

    class Config:
        from_attributes = True
