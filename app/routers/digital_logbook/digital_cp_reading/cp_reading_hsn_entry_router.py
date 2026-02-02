from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from typing import Optional
from sqlalchemy import text
from sqlalchemy.orm import Session
from datetime import date, datetime, time

from app.database import get_db
from app.utils.access_service import validate_token

router = APIRouter(
    prefix="/cp-reading-hsn-entry",
    tags=["CP Reading HSN Entry"]
)

# =====================================================
# SCHEMAS (Inside router as requested)
# =====================================================

class CPReadingHSNEntryCreate(BaseModel):
    master_id: Optional[int]
    sr_no: Optional[int]
    entry_date: Optional[date]
    entry_time: Optional[time]
    remarks: Optional[str]

    hsn_ac_ip_v: Optional[str]
    hsn_psp_ve: Optional[str]
    hsn_ac_ip_amp: Optional[str]
    hsn_op_dc_v: Optional[str]
    hsn_op_dc_amp: Optional[str]

    sv5_ac_ip_v: Optional[str]
    sv5_psp_ve: Optional[str]
    sv5_ac_ip_amp: Optional[str]
    sv5_op_dc_v: Optional[str]
    sv5_op_dc_amp: Optional[str]

    sv6_ac_ip_v: Optional[str]
    sv6_psp_ve: Optional[str]
    sv6_ac_ip_amp: Optional[str]
    sv6_op_dc_v: Optional[str]
    sv6_op_dc_amp: Optional[str]

    sv7_ac_ip_v: Optional[str]
    sv7_psp_ve: Optional[str]
    sv7_ac_ip_amp: Optional[str]
    sv7_op_dc_v: Optional[str]
    sv7_op_dc_amp: Optional[str]
    created_at : Optional[datetime] = None
    created_by :Optional[int] = None
    updated_at: Optional[datetime] = None
    updated_by: Optional[int] = None

class CPReadingHSNEntryUpdate(CPReadingHSNEntryCreate):
    pass


# =====================================================
# POST API – CREATE ENTRY
# =====================================================

@router.post("/",dependencies=[Depends(validate_token)])
def create_cp_reading_hsn_entry(
    payload: CPReadingHSNEntryCreate,
    db: Session = Depends(get_db)
):
    query = text("""
        INSERT INTO cp_reading_hsn_entry (
            master_id, sr_no, entry_date, entry_time, remarks,

            hsn_ac_ip_v, hsn_psp_ve, hsn_ac_ip_amp, hsn_op_dc_v, hsn_op_dc_amp,
            sv5_ac_ip_v, sv5_psp_ve, sv5_ac_ip_amp, sv5_op_dc_v, sv5_op_dc_amp,
            sv6_ac_ip_v, sv6_psp_ve, sv6_ac_ip_amp, sv6_op_dc_v, sv6_op_dc_amp,
            sv7_ac_ip_v, sv7_psp_ve, sv7_ac_ip_amp, sv7_op_dc_v, sv7_op_dc_amp
                    ,created_at,created_by ,updated_at ,updated_by

        )
        VALUES (
            :master_id, :sr_no, :entry_date, :entry_time, :remarks,

            :hsn_ac_ip_v, :hsn_psp_ve, :hsn_ac_ip_amp, :hsn_op_dc_v, :hsn_op_dc_amp,
            :sv5_ac_ip_v, :sv5_psp_ve, :sv5_ac_ip_amp, :sv5_op_dc_v, :sv5_op_dc_amp,
            :sv6_ac_ip_v, :sv6_psp_ve, :sv6_ac_ip_amp, :sv6_op_dc_v, :sv6_op_dc_amp,
            :sv7_ac_ip_v, :sv7_psp_ve, :sv7_ac_ip_amp, :sv7_op_dc_v, :sv7_op_dc_amp
                 ,:created_at,:created_by ,:updated_at ,:updated_by

        )
        RETURNING cp_hsn_entry_id
    """)

    result = db.execute(query, payload.dict())
    db.commit()

    return {
        "message": "CP Reading HSN Entry created successfully",
        "cp_hsn_entry_id": result.scalar()
    }


# =====================================================
# PUT API – UPDATE ENTRY
# =====================================================

@router.put("/{entry_id}",dependencies=[Depends(validate_token)])
def update_cp_reading_hsn_entry(
    entry_id: int,
    payload: CPReadingHSNEntryUpdate,
    db: Session = Depends(get_db)
):
    query = text("""
        UPDATE cp_reading_hsn_entry
        SET
            master_id = :master_id,
            sr_no = :sr_no,
            entry_date = :entry_date,
            entry_time = :entry_time,
            remarks = :remarks,

            hsn_ac_ip_v = :hsn_ac_ip_v,
            hsn_psp_ve = :hsn_psp_ve,
            hsn_ac_ip_amp = :hsn_ac_ip_amp,
            hsn_op_dc_v = :hsn_op_dc_v,
            hsn_op_dc_amp = :hsn_op_dc_amp,

            sv5_ac_ip_v = :sv5_ac_ip_v,
            sv5_psp_ve = :sv5_psp_ve,
            sv5_ac_ip_amp = :sv5_ac_ip_amp,
            sv5_op_dc_v = :sv5_op_dc_v,
            sv5_op_dc_amp = :sv5_op_dc_amp,

            sv6_ac_ip_v = :sv6_ac_ip_v,
            sv6_psp_ve = :sv6_psp_ve,
            sv6_ac_ip_amp = :sv6_ac_ip_amp,
            sv6_op_dc_v = :sv6_op_dc_v,
            sv6_op_dc_amp = :sv6_op_dc_amp,

            sv7_ac_ip_v = :sv7_ac_ip_v,
            sv7_psp_ve = :sv7_psp_ve,
            sv7_ac_ip_amp = :sv7_ac_ip_amp,
            sv7_op_dc_v = :sv7_op_dc_v,
            sv7_op_dc_amp = :sv7_op_dc_amp
                    ,created_at =:created_at
                 ,created_by =:created_by
                 ,updated_at =:updated_at
                 ,updated_by=:updated_by

        WHERE cp_hsn_entry_id = :entry_id
    """)

    params = payload.dict()
    params["entry_id"] = entry_id

    result = db.execute(query, params)
    db.commit()

    if result.rowcount == 0:
        raise HTTPException(status_code=404, detail="HSN entry not found")

    return {"message": "CP Reading HSN Entry updated successfully"}


# =====================================================
# DELETE API – DELETE ENTRY
# =====================================================

@router.delete("/{entry_id}",dependencies=[Depends(validate_token)])
def delete_cp_reading_hsn_entry(
    entry_id: int,
    db: Session = Depends(get_db)
):
    query = text("""
        DELETE FROM cp_reading_hsn_entry
        WHERE cp_hsn_entry_id = :entry_id
    """)

    result = db.execute(query, {"entry_id": entry_id})
    db.commit()

    if result.rowcount == 0:
        raise HTTPException(status_code=404, detail="HSN entry not found")

    return {"message": "CP Reading HSN Entry deleted successfully"}
