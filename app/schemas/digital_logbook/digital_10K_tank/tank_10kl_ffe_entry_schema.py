# app/schemas/tank_10kl_ffe_entry_schema.py
from datetime import datetime
from pydantic import BaseModel
from typing import Optional


class Tank10KLFfeEntryBase(BaseModel):
    master_id: Optional[int] = None

    opening_dip: Optional[float] = None
    opening_qty: Optional[float] = None

    qtv_10kl: Optional[float] = None
    received_250kva: Optional[float] = None

    fe_01: Optional[float] = None
    fe_02: Optional[float] = None
    fe_03: Optional[float] = None

    sv_08: Optional[float] = None
    ip: Optional[float] = None
    sv_09: Optional[float] = None
    sv_10: Optional[float] = None

    final_dip: Optional[float] = None
    final_qty: Optional[float] = None

    created_at : Optional[datetime] = None
    created_by :Optional[int] = None
    updated_at: Optional[datetime] = None
    updated_by: Optional[int] = None
class Tank10KLFfeEntryCreate(Tank10KLFfeEntryBase):
    pass


class Tank10KLFfeEntryUpdate(Tank10KLFfeEntryBase):
    pass
