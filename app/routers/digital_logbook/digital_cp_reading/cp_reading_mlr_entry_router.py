from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from typing import Optional
from sqlalchemy import text
from sqlalchemy.orm import Session
from datetime import date, datetime, time

from app.database import get_db
from app.utils.access_service import validate_token

router = APIRouter(
    prefix="/cp-reading-mlr-entry",
    tags=["CP Reading MLR Entry"]
)

# =====================================================
# SCHEMAS (Inside router as requested)
# =====================================================

class CPReadingMLREntryCreate(BaseModel):
    master_id: Optional[int]
    sr_no: Optional[int]
    entry_date: Optional[date]
    entry_time: Optional[time]
    remarks: Optional[str]

    ner_ac_ip_v: Optional[str]
    ner_psp_ve: Optional[str]
    ner_ac_ip_amp: Optional[str]
    ner_op_dc_v: Optional[str]
    ner_op_dc_amp: Optional[str]

    sv3_ac_ip_v: Optional[str]
    sv3_psp_ve: Optional[str]
    sv3_ac_ip_amp: Optional[str]
    sv3_op_dc_v: Optional[str]
    sv3_op_dc_amp: Optional[str]

    sv4_ac_ip_v: Optional[str]
    sv4_psp_ve: Optional[str]
    sv4_ac_ip_amp: Optional[str]
    sv4_op_dc_v: Optional[str]
    sv4_op_dc_amp: Optional[str]

    created_at : Optional[datetime] = None
    created_by :Optional[int] = None
    updated_at: Optional[datetime] = None
    updated_by: Optional[int] = None
class CPReadingMLREntryUpdate(CPReadingMLREntryCreate):
    pass


# =====================================================
# POST API – CREATE ENTRY
# =====================================================

@router.post("/",dependencies=[Depends(validate_token)])
def create_cp_reading_mlr_entry(
    payload: CPReadingMLREntryCreate,
    db: Session = Depends(get_db)
):
    query = text("""
        INSERT INTO cp_reading_mlr_entry (
            master_id, sr_no, entry_date, entry_time, remarks,

            ner_ac_ip_v, ner_psp_ve, ner_ac_ip_amp, ner_op_dc_v, ner_op_dc_amp,
            sv3_ac_ip_v, sv3_psp_ve, sv3_ac_ip_amp, sv3_op_dc_v, sv3_op_dc_amp,
            sv4_ac_ip_v, sv4_psp_ve, sv4_ac_ip_amp, sv4_op_dc_v, sv4_op_dc_amp
           ,created_at,created_by ,updated_at ,updated_by

                 )
        VALUES (
            :master_id, :sr_no, :entry_date, :entry_time, :remarks,

            :ner_ac_ip_v, :ner_psp_ve, :ner_ac_ip_amp, :ner_op_dc_v, :ner_op_dc_amp,
            :sv3_ac_ip_v, :sv3_psp_ve, :sv3_ac_ip_amp, :sv3_op_dc_v, :sv3_op_dc_amp,
            :sv4_ac_ip_v, :sv4_psp_ve, :sv4_ac_ip_amp, :sv4_op_dc_v, :sv4_op_dc_amp
        ,:created_at,:created_by ,:updated_at ,:updated_by

                 )
        RETURNING cp_mlr_entry_id
    """)

    result = db.execute(query, payload.dict())
    db.commit()

    return {
        "message": "CP Reading MLR Entry created successfully",
        "cp_mlr_entry_id": result.scalar()
    }


# =====================================================
# PUT API – UPDATE ENTRY
# =====================================================

@router.put("/{entry_id}",dependencies=[Depends(validate_token)])
def update_cp_reading_mlr_entry(
    entry_id: int,
    payload: CPReadingMLREntryUpdate,
    db: Session = Depends(get_db)
):
    query = text("""
        UPDATE cp_reading_mlr_entry
        SET
            master_id = :master_id,
            sr_no = :sr_no,
            entry_date = :entry_date,
            entry_time = :entry_time,
            remarks = :remarks,

            ner_ac_ip_v = :ner_ac_ip_v,
            ner_psp_ve = :ner_psp_ve,
            ner_ac_ip_amp = :ner_ac_ip_amp,
            ner_op_dc_v = :ner_op_dc_v,
            ner_op_dc_amp = :ner_op_dc_amp,

            sv3_ac_ip_v = :sv3_ac_ip_v,
            sv3_psp_ve = :sv3_psp_ve,
            sv3_ac_ip_amp = :sv3_ac_ip_amp,
            sv3_op_dc_v = :sv3_op_dc_v,
            sv3_op_dc_amp = :sv3_op_dc_amp,

            sv4_ac_ip_v = :sv4_ac_ip_v,
            sv4_psp_ve = :sv4_psp_ve,
            sv4_ac_ip_amp = :sv4_ac_ip_amp,
            sv4_op_dc_v = :sv4_op_dc_v,
            sv4_op_dc_amp = :sv4_op_dc_amp
                             ,created_at =:created_at ,created_by =:created_by ,updated_at =:updated_at ,updated_by=:updated_by

        WHERE cp_mlr_entry_id = :entry_id
    """)

    params = payload.dict()
    params["entry_id"] = entry_id

    result = db.execute(query, params)
    db.commit()

    if result.rowcount == 0:
        raise HTTPException(status_code=404, detail="MLR entry not found")

    return {"message": "CP Reading MLR Entry updated successfully"}


# =====================================================
# DELETE API – DELETE ENTRY
# =====================================================

@router.delete("/{entry_id}",dependencies=[Depends(validate_token)])
def delete_cp_reading_mlr_entry(
    entry_id: int,
    db: Session = Depends(get_db)
):
    query = text("""
        DELETE FROM cp_reading_mlr_entry
        WHERE cp_mlr_entry_id = :entry_id
    """)

    result = db.execute(query, {"entry_id": entry_id})
    db.commit()

    if result.rowcount == 0:
        raise HTTPException(status_code=404, detail="MLR entry not found")

    return {"message": "CP Reading MLR Entry deleted successfully"}
