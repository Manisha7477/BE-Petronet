# app/schemas/erv_logbook_schema.py
from pydantic import BaseModel
from typing import Optional
from datetime import date, datetime, time


class ErvLogbookBase(BaseModel):
    station: Optional[str] = None
    station_in_charge: Optional[str] = None
    shift: Optional[str] = None
    start_time: Optional[time] = None
    logbook_date: Optional[date] = None

    created_at : Optional[datetime] = None
    created_by :Optional[int] = None
    updated_at: Optional[datetime] = None
    updated_by: Optional[int] = None

class ErvLogbookCreate(ErvLogbookBase):
    pass


class ErvLogbookUpdate(ErvLogbookBase):
    pass
