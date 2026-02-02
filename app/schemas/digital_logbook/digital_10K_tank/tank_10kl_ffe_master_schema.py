# app/schemas/tank_10kl_ffe_schema.py
from fastapi import UploadFile
from pydantic import BaseModel
from typing import Optional
from datetime import date, datetime, time


class Tank10KLFfeBase(BaseModel):
    station: Optional[str] = None
    station_in_charge: Optional[str] = None
    shift: Optional[str] = None
    start_time: Optional[datetime] = None
    entry_date: Optional[date] = None
    status: Optional[str] = None


    sign_shift_a: Optional[str] = None
    sign_shift_b: Optional[str] = None
    sign_shift_c: Optional[str] = None
    sign_station_incharge: Optional[str] = None


    name_shift_a: Optional[str] = None
    name_shift_b: Optional[str] = None
    name_shift_c: Optional[str] = None
    name_station_incharge: Optional[str] = None

    created_at : Optional[datetime] = None
    created_by :Optional[int] = None
    updated_at: Optional[datetime] = None
    updated_by: Optional[int] = None


class Tank10KLFfeCreate(Tank10KLFfeBase):
    pass


class Tank10KLFfeUpdate(Tank10KLFfeBase):
    pass
