from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from typing import Optional
from sqlalchemy import text
from sqlalchemy.orm import Session
from datetime import date, datetime, time
from decimal import Decimal

from app.database import get_db
from app.utils.access_service import validate_token

router = APIRouter(
    prefix="/kptcl-dkn-entry",
    tags=["KPTCL DKN Entry"],dependencies=[Depends(validate_token)]
)

# =====================================================
# SCHEMAS (Inside router as requested)
# =====================================================

class KPTCLDKNEntryCreate(BaseModel):
    master_id: Optional[int]

    reading_date: Optional[date]
    reading_time: Optional[time]

    kwh: Optional[Decimal]
    kvah: Optional[Decimal]
    pf_meter: Optional[Decimal]

    calculated_pf_day: Optional[str]
    calculated_pf_month: Optional[str]
    created_at : Optional[datetime] = None
    created_by :Optional[int] = None
    updated_at: Optional[datetime] = None
    updated_by: Optional[int] = None

class KPTCLDKNEntryUpdate(KPTCLDKNEntryCreate):
    pass


# =====================================================
# POST API – CREATE ENTRY
# =====================================================

@router.post("/")
def create_kptcl_dkn_entry(
    payload: KPTCLDKNEntryCreate,
    db: Session = Depends(get_db)
):
    query = text("""
        INSERT INTO kptcl_dkn_entry (
            master_id,
            reading_date,
            reading_time,
            kwh,
            kvah,
            pf_meter,
            calculated_pf_day,
            calculated_pf_month
                    ,created_at,created_by ,updated_at ,updated_by

        )
        VALUES (
            :master_id,
            :reading_date,
            :reading_time,
            :kwh,
            :kvah,
            :pf_meter,
            :calculated_pf_day,
            :calculated_pf_month
                 ,:created_at,:created_by ,:updated_at ,:updated_by

        )
        RETURNING kptcl_dkn_entry_id
    """)

    result = db.execute(query, payload.dict())
    db.commit()

    return {
        "message": "KPTCL DKN Entry created successfully",
        "kptcl_dkn_entry_id": result.scalar()
    }


# =====================================================
# PUT API – UPDATE ENTRY
# =====================================================

@router.put("/{entry_id}")
def update_kptcl_dkn_entry(
    entry_id: int,
    payload: KPTCLDKNEntryUpdate,
    db: Session = Depends(get_db)
):
    query = text("""
        UPDATE kptcl_dkn_entry
        SET
            master_id = :master_id,
            reading_date = :reading_date,
            reading_time = :reading_time,
            kwh = :kwh,
            kvah = :kvah,
            pf_meter = :pf_meter,
            calculated_pf_day = :calculated_pf_day,
            calculated_pf_month = :calculated_pf_month
                             ,created_at =:created_at ,created_by =:created_by ,updated_at =:updated_at ,updated_by=:updated_by

        WHERE kptcl_dkn_entry_id = :entry_id
    """)

    params = payload.dict()
    params["entry_id"] = entry_id

    result = db.execute(query, params)
    db.commit()

    if result.rowcount == 0:
        raise HTTPException(status_code=404, detail="KPTCL DKN entry not found")

    return {"message": "KPTCL DKN Entry updated successfully"}


# =====================================================
# DELETE API – DELETE ENTRY
# =====================================================

@router.delete("/{entry_id}")
def delete_kptcl_dkn_entry(
    entry_id: int,
    db: Session = Depends(get_db)
):
    query = text("""
        DELETE FROM kptcl_dkn_entry
        WHERE kptcl_dkn_entry_id = :entry_id
    """)

    result = db.execute(query, {"entry_id": entry_id})
    db.commit()

    if result.rowcount == 0:
        raise HTTPException(status_code=404, detail="KPTCL DKN entry not found")

    return {"message": "KPTCL DKN Entry deleted successfully"}
