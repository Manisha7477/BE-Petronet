# app/schemas/product_dispatch_hourly_schema.py
from pydantic import BaseModel
from typing import Optional
from datetime import date, datetime, time


class ProductDispatchHourlyBase(BaseModel):
    category_master_id: Optional[int] = None

    # BASIC
    log_date: Optional[date] = None
    log_time: Optional[time] = None

    # MANGALORE
    mangalore_pres: Optional[float] = None
    mangalore_tnk: Optional[float] = None
    mangalore_suc: Optional[float] = None
    mangalore_vol: Optional[float] = None
    mangalore_cur: Optional[float] = None
    mangalore_den: Optional[float] = None
    mangalore_tmp: Optional[float] = None
    mangalore_flw: Optional[float] = None

    # NADIYA
    nadiya_pres: Optional[float] = None
    nadiya_vlv: Optional[float] = None
    nadiya_mat: Optional[float] = None
    nadiya_flw: Optional[float] = None

    # HASSAN HBS
    hassan_pres: Optional[float] = None
    hassan_bat: Optional[float] = None
    hassan_mat: Optional[float] = None
    hassan_qty: Optional[float] = None
    hassan_den: Optional[float] = None
    hassan_frm: Optional[float] = None
    hassan_flw: Optional[float] = None

    # BANGALORE HBS
    bangalore_pres: Optional[float] = None
    bangalore_bat: Optional[float] = None
    bangalore_mat: Optional[float] = None
    bangalore_frm: Optional[float] = None
    bangalore_to: Optional[float] = None
    bangalore_flw: Optional[float] = None
    bangalore_tnk: Optional[float] = None

    created_at : Optional[datetime] = None
    created_by :Optional[int] = None
    updated_at: Optional[datetime] = None
    updated_by: Optional[int] = None

class ProductDispatchHourlyCreate(ProductDispatchHourlyBase):
    pass


class ProductDispatchHourlyUpdate(ProductDispatchHourlyBase):
    pass
