# app/schemas/product_dispatch_shutdown_schema.py
from pydantic import BaseModel
from typing import Optional
from datetime import date, datetime


class ProductDispatchShutdownBase(BaseModel):
    category_master_id: Optional[int] = None

    log_date: Optional[date] = None

    # SHIFT V
    shift_v_from: Optional[float] = None
    shift_v_to: Optional[float] = None
    shift_v_sub_total: Optional[float] = None

    # SHIFT W
    shift_w_from: Optional[float] = None
    shift_w_to: Optional[float] = None
    shift_w_sub_total: Optional[float] = None

    # SHIFT C
    shift_c_from: Optional[float] = None
    shift_c_to: Optional[float] = None
    shift_c_sub_total: Optional[float] = None

    # SUMMARY
    total: Optional[float] = None
    previous: Optional[float] = None
    sd_hours: Optional[float] = None
    cumulative: Optional[float] = None
    reason_remarks: Optional[str] = None

    created_at : Optional[datetime] = None
    created_by :Optional[int] = None
    updated_at: Optional[datetime] = None
    updated_by: Optional[int] = None

class ProductDispatchShutdownCreate(ProductDispatchShutdownBase):
    pass


class ProductDispatchShutdownUpdate(ProductDispatchShutdownBase):
    pass
