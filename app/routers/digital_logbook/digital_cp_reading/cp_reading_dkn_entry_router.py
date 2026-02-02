from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from typing import Optional
from sqlalchemy import text
from sqlalchemy.orm import Session
from datetime import date, datetime, time

from app.database import get_db
from app.utils.access_service import validate_token

router = APIRouter(
    prefix="/cp-reading-dkn-entry",
    tags=["CP Reading DKN Entry"]
)

# =====================================================
# SCHEMAS (Defined inside router as requested)
# =====================================================

class CPReadingDKNEntryCreate(BaseModel):
    master_id: Optional[int]
    sr_no: Optional[int]
    entry_date: Optional[date]
    entry_time: Optional[time]
    remarks: Optional[str]

    dkn_ac_ip_v: Optional[str]
    dkn_psp_ve: Optional[str]
    dkn_ac_ip_amp: Optional[str]
    dkn_op_dc_v: Optional[str]
    dkn_op_dc_amp: Optional[str]

    svs_ac_ip_v: Optional[str]
    svs_psp_ve: Optional[str]
    svs_ac_ip_amp: Optional[str]
    svs_op_dc_v: Optional[str]
    svs_op_dc_amp: Optional[str]

    ipstn_ac_ip_v: Optional[str]
    ipstn_psp_ve: Optional[str]
    ipstn_ac_ip_amp: Optional[str]
    ipstn_op_dc_v: Optional[str]
    ipstn_op_dc_amp: Optional[str]

    sv9_ac_ip_v: Optional[str]
    sv9_psp_ve: Optional[str]
    sv9_ac_ip_amp: Optional[str]
    sv9_op_dc_v: Optional[str]
    sv9_op_dc_amp: Optional[str]

    sv10_ac_ip_v: Optional[str]
    sv10_psp_ve: Optional[str]
    sv10_ac_ip_amp: Optional[str]
    sv10_op_dc_v: Optional[str]
    sv10_op_dc_amp: Optional[str]
    

    created_at : Optional[datetime] 
    created_by :Optional[int] 
    updated_at: Optional[datetime] 
    updated_by: Optional[int] 


class CPReadingDKNEntryUpdate(CPReadingDKNEntryCreate):
    pass


# =====================================================
# POST API – CREATE ENTRY
# =====================================================

@router.post("/",dependencies=[Depends(validate_token)])
def create_cp_reading_dkn_entry(
    payload: CPReadingDKNEntryCreate,
    db: Session = Depends(get_db)
):
    query = text("""
        INSERT INTO cp_reading_dkn_entry (
            master_id, sr_no, entry_date, entry_time, remarks,

            dkn_ac_ip_v, dkn_psp_ve, dkn_ac_ip_amp, dkn_op_dc_v, dkn_op_dc_amp,
            svs_ac_ip_v, svs_psp_ve, svs_ac_ip_amp, svs_op_dc_v, svs_op_dc_amp,
            ipstn_ac_ip_v, ipstn_psp_ve, ipstn_ac_ip_amp, ipstn_op_dc_v, ipstn_op_dc_amp,
            sv9_ac_ip_v, sv9_psp_ve, sv9_ac_ip_amp, sv9_op_dc_v, sv9_op_dc_amp,
            sv10_ac_ip_v, sv10_psp_ve, sv10_ac_ip_amp, sv10_op_dc_v, sv10_op_dc_amp,created_at,created_by ,updated_at ,updated_by
        
        )
        VALUES (
            :master_id, :sr_no, :entry_date, :entry_time, :remarks,

            :dkn_ac_ip_v, :dkn_psp_ve, :dkn_ac_ip_amp, :dkn_op_dc_v, :dkn_op_dc_amp,
            :svs_ac_ip_v, :svs_psp_ve, :svs_ac_ip_amp, :svs_op_dc_v, :svs_op_dc_amp,
            :ipstn_ac_ip_v, :ipstn_psp_ve, :ipstn_ac_ip_amp, :ipstn_op_dc_v, :ipstn_op_dc_amp,
            :sv9_ac_ip_v, :sv9_psp_ve, :sv9_ac_ip_amp, :sv9_op_dc_v, :sv9_op_dc_amp,
            :sv10_ac_ip_v, :sv10_psp_ve, :sv10_ac_ip_amp, :sv10_op_dc_v, :sv10_op_dc_amp,:created_at,:created_by ,:updated_at ,:updated_by
        
        )
        RETURNING cp_dkn_entry_id
    """)

    result = db.execute(query, payload.dict())
    db.commit()

    return {
        "message": "CP Reading DKN Entry created successfully",
        "id": result.scalar()
    }


# =====================================================
# PUT API – UPDATE ENTRY
# =====================================================

@router.put("/{entry_id}",dependencies=[Depends(validate_token)])
def update_cp_reading_dkn_entry(
    entry_id: int,
    payload: CPReadingDKNEntryUpdate,
    db: Session = Depends(get_db)
):
    query = text("""
        UPDATE cp_reading_dkn_entry
        SET
            master_id = :master_id,
            sr_no = :sr_no,
            entry_date = :entry_date,
            entry_time = :entry_time,
            remarks = :remarks,

            dkn_ac_ip_v = :dkn_ac_ip_v,
            dkn_psp_ve = :dkn_psp_ve,
            dkn_ac_ip_amp = :dkn_ac_ip_amp,
            dkn_op_dc_v = :dkn_op_dc_v,
            dkn_op_dc_amp = :dkn_op_dc_amp,

            svs_ac_ip_v = :svs_ac_ip_v,
            svs_psp_ve = :svs_psp_ve,
            svs_ac_ip_amp = :svs_ac_ip_amp,
            svs_op_dc_v = :svs_op_dc_v,
            svs_op_dc_amp = :svs_op_dc_amp,

            ipstn_ac_ip_v = :ipstn_ac_ip_v,
            ipstn_psp_ve = :ipstn_psp_ve,
            ipstn_ac_ip_amp = :ipstn_ac_ip_amp,
            ipstn_op_dc_v = :ipstn_op_dc_v,
            ipstn_op_dc_amp = :ipstn_op_dc_amp,

            sv9_ac_ip_v = :sv9_ac_ip_v,
            sv9_psp_ve = :sv9_psp_ve,
            sv9_ac_ip_amp = :sv9_ac_ip_amp,
            sv9_op_dc_v = :sv9_op_dc_v,
            sv9_op_dc_amp = :sv9_op_dc_amp,

            sv10_ac_ip_v = :sv10_ac_ip_v,
            sv10_psp_ve = :sv10_psp_ve,
            sv10_ac_ip_amp = :sv10_ac_ip_amp,
            sv10_op_dc_v = :sv10_op_dc_v,
            sv10_op_dc_amp = :sv10_op_dc_amp,
                 created_at=:created_at
                 ,created_by=:created_by
                  ,updated_at=:updated_at
                  ,updated_by=:updated_by
        WHERE cp_dkn_entry_id = :entry_id
    """)

    params = payload.dict()
    params["entry_id"] = entry_id

    result = db.execute(query, params)
    db.commit()

    if result.rowcount == 0:
        raise HTTPException(status_code=404, detail="Entry not found")

    return {"message": "CP Reading DKN Entry updated successfully"}


# =====================================================
# DELETE API – DELETE ENTRY
# =====================================================

@router.delete("/{entry_id}",dependencies=[Depends(validate_token)])
def delete_cp_reading_dkn_entry(
    entry_id: int,
    db: Session = Depends(get_db)
):
    query = text("""
        DELETE FROM cp_reading_dkn_entry
        WHERE cp_dkn_entry_id = :entry_id
    """)

    result = db.execute(query, {"entry_id": entry_id})
    db.commit()

    if result.rowcount == 0:
        raise HTTPException(status_code=404, detail="Entry not found")

    return {"message": "CP Reading DKN Entry deleted successfully"}
