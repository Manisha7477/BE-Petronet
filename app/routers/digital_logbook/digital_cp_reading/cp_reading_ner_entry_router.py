from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from typing import Optional
from sqlalchemy import text
from sqlalchemy.orm import Session
from datetime import date, datetime, time

from app.database import get_db
from app.utils.access_service import validate_token

router = APIRouter(
    prefix="/cp-reading-ner-entry",
    tags=["CP Reading NER Entry"]
)

# =====================================================
# SCHEMAS (Inside router as requested)
# =====================================================

class CPReadingNEREntryCreate(BaseModel):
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

    ip_stn_ac_ip_v: Optional[str]
    ip_stn_psp_ve: Optional[str]
    ip_stn_ac_ip_amp: Optional[str]
    ip_stn_op_dc_v: Optional[str]
    ip_stn_op_dc_amp: Optional[str]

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
    created_at : Optional[datetime] = None
    created_by :Optional[int] = None
    updated_at: Optional[datetime] = None
    updated_by: Optional[int] = None


class CPReadingNEREntryUpdate(CPReadingNEREntryCreate):
    pass


# =====================================================
# POST API – CREATE ENTRY
# =====================================================

@router.post("/",dependencies=[Depends(validate_token)])
def create_cp_reading_ner_entry(
    payload: CPReadingNEREntryCreate,
    db: Session = Depends(get_db)
):
    query = text("""
        INSERT INTO cp_reading_ner_entry (
            master_id, sr_no, entry_date, entry_time, remarks,

            dkn_ac_ip_v, dkn_psp_ve, dkn_ac_ip_amp, dkn_op_dc_v, dkn_op_dc_amp,
            svs_ac_ip_v, svs_psp_ve, svs_ac_ip_amp, svs_op_dc_v, svs_op_dc_amp,
            ip_stn_ac_ip_v, ip_stn_psp_ve, ip_stn_ac_ip_amp, ip_stn_op_dc_v, ip_stn_op_dc_amp,
            sv9_ac_ip_v, sv9_psp_ve, sv9_ac_ip_amp, sv9_op_dc_v, sv9_op_dc_amp,
            sv10_ac_ip_v, sv10_psp_ve, sv10_ac_ip_amp, sv10_op_dc_v, sv10_op_dc_amp
          ,created_at,created_by ,updated_at ,updated_by

                 )
        VALUES (
            :master_id, :sr_no, :entry_date, :entry_time, :remarks,

            :dkn_ac_ip_v, :dkn_psp_ve, :dkn_ac_ip_amp, :dkn_op_dc_v, :dkn_op_dc_amp,
            :svs_ac_ip_v, :svs_psp_ve, :svs_ac_ip_amp, :svs_op_dc_v, :svs_op_dc_amp,
            :ip_stn_ac_ip_v, :ip_stn_psp_ve, :ip_stn_ac_ip_amp, :ip_stn_op_dc_v, :ip_stn_op_dc_amp,
            :sv9_ac_ip_v, :sv9_psp_ve, :sv9_ac_ip_amp, :sv9_op_dc_v, :sv9_op_dc_amp,
            :sv10_ac_ip_v, :sv10_psp_ve, :sv10_ac_ip_amp, :sv10_op_dc_v, :sv10_op_dc_amp
        ,:created_at,:created_by ,:updated_at ,:updated_by

                 )
        RETURNING cp_ner_entry_id
    """)

    result = db.execute(query, payload.dict())
    db.commit()

    return {
        "message": "CP Reading NER Entry created successfully",
        "cp_ner_entry_id": result.scalar()
    }


# =====================================================
# PUT API – UPDATE ENTRY
# =====================================================

@router.put("/{entry_id}",dependencies=[Depends(validate_token)])
def update_cp_reading_ner_entry(
    entry_id: int,
    payload: CPReadingNEREntryUpdate,
    db: Session = Depends(get_db)
):
    query = text("""
        UPDATE cp_reading_ner_entry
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

            ip_stn_ac_ip_v = :ip_stn_ac_ip_v,
            ip_stn_psp_ve = :ip_stn_psp_ve,
            ip_stn_ac_ip_amp = :ip_stn_ac_ip_amp,
            ip_stn_op_dc_v = :ip_stn_op_dc_v,
            ip_stn_op_dc_amp = :ip_stn_op_dc_amp,

            sv9_ac_ip_v = :sv9_ac_ip_v,
            sv9_psp_ve = :sv9_psp_ve,
            sv9_ac_ip_amp = :sv9_ac_ip_amp,
            sv9_op_dc_v = :sv9_op_dc_v,
            sv9_op_dc_amp = :sv9_op_dc_amp,

            sv10_ac_ip_v = :sv10_ac_ip_v,
            sv10_psp_ve = :sv10_psp_ve,
            sv10_ac_ip_amp = :sv10_ac_ip_amp,
            sv10_op_dc_v = :sv10_op_dc_v,
            sv10_op_dc_amp = :sv10_op_dc_amp
                             ,created_at =:created_at ,created_by =:created_by ,updated_at =:updated_at ,updated_by=:updated_by

        WHERE cp_ner_entry_id = :entry_id
    """)

    params = payload.dict()
    params["entry_id"] = entry_id

    result = db.execute(query, params)
    db.commit()

    if result.rowcount == 0:
        raise HTTPException(status_code=404, detail="NER entry not found")

    return {"message": "CP Reading NER Entry updated successfully"}


# =====================================================
# DELETE API – DELETE ENTRY
# =====================================================

@router.delete("/{entry_id}",dependencies=[Depends(validate_token)])
def delete_cp_reading_ner_entry(
    entry_id: int,
    db: Session = Depends(get_db)
):
    query = text("""
        DELETE FROM cp_reading_ner_entry
        WHERE cp_ner_entry_id = :entry_id
    """)

    result = db.execute(query, {"entry_id": entry_id})
    db.commit()

    if result.rowcount == 0:
        raise HTTPException(status_code=404, detail="NER entry not found")

    return {"message": "CP Reading NER Entry deleted successfully"}
