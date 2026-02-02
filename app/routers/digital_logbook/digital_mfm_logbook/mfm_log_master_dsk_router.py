from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from typing import Optional
from sqlalchemy import text
from sqlalchemy.orm import Session
from datetime import date, datetime, time

from app.database import get_db
from app.utils.access_service import validate_token

router = APIRouter(
    prefix="/mfm-log-master-dkn",
    tags=["MFM Log Master DKN"],dependencies=[Depends(validate_token)]
)

# =====================================================
# SCHEMAS (ALL FIELDS)
# =====================================================

class MFMLogMasterCreate(BaseModel):
    station: Optional[str]
    station_in_charge: Optional[str]
    document_no: Optional[str]
    shift: Optional[str]
    start_time: Optional[time]
    log_date: Optional[date]
    status: Optional[str]

    shift_a_tank_taken_over: Optional[str]
    shift_a_tank_handed_over: Optional[str]

    shift_b_tank_taken_over: Optional[str]
    shift_b_tank_handed_over: Optional[str]

    shift_c_tank_taken_over: Optional[str]
    shift_c_tank_handed_over: Optional[str]

    qty_pumped_from_mangalore: Optional[float]
    receipt_at_hassan: Optional[float]
    receipt_at_bangalore: Optional[float]

    qty_available_interface_tank_101: Optional[float]
    qty_available_interface_tank_102: Optional[float]

    loss_gain_101: Optional[float]
    loss_gain_102: Optional[float]

    qty_pumped_last_24hrs: Optional[float]
    qty_pumped_pl_t: Optional[float]
    qty_pumped_month: Optional[float]
    qty_pumped_year: Optional[float]

    euro_hsd: Optional[float]
    bsv_hsd: Optional[float]
    sk_o: Optional[float]
    ms: Optional[float]
    total_product: Optional[float]

    hrs_operation_last_24hrs: Optional[float]
    hrs_operation_month: Optional[float]
    hrs_operation_year: Optional[float]

    sump_tank_dip_0700hrs: Optional[float]

    diesel_dg_tank: Optional[float]
    diesel_dg_set_tank: Optional[float]
    diesel_ffdu_3_ser_tank: Optional[float]
    diesel_ffdu_4_ser_tank: Optional[float]
    diesel_ffdu_5_ser_tank: Optional[float]

    remarks: Optional[str]

    created_at : Optional[datetime] = None
    created_by :Optional[int] = None
    updated_at: Optional[datetime] = None
    updated_by: Optional[int] = None

class MFMLogMasterUpdate(MFMLogMasterCreate):
    pass


# =====================================================
# POST — CREATE MASTER
# =====================================================

@router.post("/")
def create_mfm_log_master_dkn(
    payload: MFMLogMasterCreate,
    db: Session = Depends(get_db)
):
    query = text("""
        INSERT INTO mfm_log_master_dkn (
            station, station_in_charge, document_no, shift,
            start_time, log_date, status,

            shift_a_tank_taken_over, shift_a_tank_handed_over,
            shift_b_tank_taken_over, shift_b_tank_handed_over,
            shift_c_tank_taken_over, shift_c_tank_handed_over,

            qty_pumped_from_mangalore, receipt_at_hassan, receipt_at_bangalore,
            qty_available_interface_tank_101, qty_available_interface_tank_102,
            loss_gain_101, loss_gain_102,
            qty_pumped_last_24hrs, qty_pumped_pl_t,
            qty_pumped_month, qty_pumped_year,

            euro_hsd, bsv_hsd, sk_o, ms, total_product,

            hrs_operation_last_24hrs, hrs_operation_month, hrs_operation_year,
            sump_tank_dip_0700hrs,

            diesel_dg_tank, diesel_dg_set_tank,
            diesel_ffdu_3_ser_tank, diesel_ffdu_4_ser_tank, diesel_ffdu_5_ser_tank,

            remarks   ,created_at,created_by ,updated_at ,updated_by

        )
        VALUES (
            :station, :station_in_charge, :document_no, :shift,
            :start_time, :log_date, :status,

            :shift_a_tank_taken_over, :shift_a_tank_handed_over,
            :shift_b_tank_taken_over, :shift_b_tank_handed_over,
            :shift_c_tank_taken_over, :shift_c_tank_handed_over,

            :qty_pumped_from_mangalore, :receipt_at_hassan, :receipt_at_bangalore,
            :qty_available_interface_tank_101, :qty_available_interface_tank_102,
            :loss_gain_101, :loss_gain_102,
            :qty_pumped_last_24hrs, :qty_pumped_pl_t,
            :qty_pumped_month, :qty_pumped_year,

            :euro_hsd, :bsv_hsd, :sk_o, :ms, :total_product,

            :hrs_operation_last_24hrs, :hrs_operation_month, :hrs_operation_year,
            :sump_tank_dip_0700hrs,

            :diesel_dg_tank, :diesel_dg_set_tank,
            :diesel_ffdu_3_ser_tank, :diesel_ffdu_4_ser_tank, :diesel_ffdu_5_ser_tank,

            :remarks,:created_at,:created_by ,:updated_at ,:updated_by

        )
        RETURNING mfm_log_dkn_id
    """)

    result = db.execute(query, payload.dict())
    db.commit()

    return {
        "message": "MFM Log Master (DKN) created successfully",
        "mfm_log_dkn_id": result.scalar()
    }


# =====================================================
# PUT — FULL UPDATE (ALL FIELDS)
# =====================================================

@router.put("/{mfm_log_dkn_id}")
def update_mfm_log_master_dkn(
    mfm_log_dkn_id: int,
    payload: MFMLogMasterUpdate,
    db: Session = Depends(get_db)
):
    params = payload.dict()
    params["id"] = mfm_log_dkn_id

    query = text("""
        UPDATE mfm_log_master_dkn
        SET
            station = :station,
            station_in_charge = :station_in_charge,
            document_no = :document_no,
            shift = :shift,
            start_time = :start_time,
            log_date = :log_date,
            status = :status,

            shift_a_tank_taken_over = :shift_a_tank_taken_over,
            shift_a_tank_handed_over = :shift_a_tank_handed_over,
            shift_b_tank_taken_over = :shift_b_tank_taken_over,
            shift_b_tank_handed_over = :shift_b_tank_handed_over,
            shift_c_tank_taken_over = :shift_c_tank_taken_over,
            shift_c_tank_handed_over = :shift_c_tank_handed_over,

            qty_pumped_from_mangalore = :qty_pumped_from_mangalore,
            receipt_at_hassan = :receipt_at_hassan,
            receipt_at_bangalore = :receipt_at_bangalore,

            qty_available_interface_tank_101 = :qty_available_interface_tank_101,
            qty_available_interface_tank_102 = :qty_available_interface_tank_102,

            loss_gain_101 = :loss_gain_101,
            loss_gain_102 = :loss_gain_102,

            qty_pumped_last_24hrs = :qty_pumped_last_24hrs,
            qty_pumped_pl_t = :qty_pumped_pl_t,
            qty_pumped_month = :qty_pumped_month,
            qty_pumped_year = :qty_pumped_year,

            euro_hsd = :euro_hsd,
            bsv_hsd = :bsv_hsd,
            sk_o = :sk_o,
            ms = :ms,
            total_product = :total_product,

            hrs_operation_last_24hrs = :hrs_operation_last_24hrs,
            hrs_operation_month = :hrs_operation_month,
            hrs_operation_year = :hrs_operation_year,

            sump_tank_dip_0700hrs = :sump_tank_dip_0700hrs,

            diesel_dg_tank = :diesel_dg_tank,
            diesel_dg_set_tank = :diesel_dg_set_tank,
            diesel_ffdu_3_ser_tank = :diesel_ffdu_3_ser_tank,
            diesel_ffdu_4_ser_tank = :diesel_ffdu_4_ser_tank,
            diesel_ffdu_5_ser_tank = :diesel_ffdu_5_ser_tank,

            remarks = :remarks ,created_at =:created_at ,created_by =:created_by ,updated_at =:updated_at ,updated_by=:updated_by

        WHERE mfm_log_dkn_id = :id
    """)

    result = db.execute(query, params)
    db.commit()

    if result.rowcount == 0:
        raise HTTPException(status_code=404, detail="MFM Log Master not found")

    return {"message": "MFM Log Master (DKN) updated successfully"}


# =====================================================
# DELETE
# =====================================================

@router.delete("/{mfm_log_dkn_id}")
def delete_mfm_log_master_dkn(
    mfm_log_dkn_id: int,
    db: Session = Depends(get_db)
):
    result = db.execute(
        text("DELETE FROM mfm_log_master_dkn WHERE mfm_log_dkn_id = :id"),
        {"id": mfm_log_dkn_id}
    )
    db.commit()

    if result.rowcount == 0:
        raise HTTPException(status_code=404, detail="MFM Log Master not found")

    return {"message": "MFM Log Master (DKN) deleted successfully"}
