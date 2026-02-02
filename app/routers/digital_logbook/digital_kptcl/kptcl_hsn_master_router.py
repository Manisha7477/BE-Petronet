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
    prefix="/kptcl-hsn-master",
    tags=["KPTCL HSN Master"],dependencies=[Depends(validate_token)]
)

# =====================================================
# SCHEMAS (Inside router as requested)
# =====================================================

class KPTCLHSNMasterCreate(BaseModel):
    station_name: Optional[str]
    station_incharge: Optional[str]
    shift: Optional[str]
    start_time: Optional[time]
    log_date: Optional[date]
    document_number: Optional[str]
    status: Optional[str]

    billing_kwh_rdg: Optional[Decimal]
    billing_kvah_rdg: Optional[Decimal]
    monthly_avg_pf: Optional[Decimal]
    monthly_avg_kva: Optional[Decimal]


    created_at : Optional[datetime] = None
    created_by :Optional[int] = None
    updated_at: Optional[datetime] = None
    updated_by: Optional[int] = None

class KPTCLHSNMasterUpdate(KPTCLHSNMasterCreate):
    pass


# =====================================================
# POST API – CREATE MASTER
# =====================================================
@router.get("/logbook/kptcl/hsn/{ms_logbook_id}")
def get_kptcl_hsn(ms_logbook_id: int, db: Session = Depends(get_db)):
    shift = db.execute(text("""
        SELECT * FROM logbook_shift_master
        WHERE ms_logbook_id = :id
    """), {"id": ms_logbook_id}).mappings().first()

    if not shift:
        raise HTTPException(404, "Shift master not found")

    kptcl_id = shift["kptcl_hsn_id"]
    if not kptcl_id:
        return {
            "ms_logbook_id": ms_logbook_id,
            "module": "kptcl_hsn",
            "message": "KPTCL HSN not created",
            "data": None
        }

    master = db.execute(text("""
        SELECT * FROM kptcl_hsn_master
        WHERE kptcl_hsn_id = :id
    """), {"id": kptcl_id}).mappings().first()

    entries = db.execute(text("""
        SELECT * FROM kptcl_hsn_entry
        WHERE master_id = :id
        ORDER BY reading_date, reading_time
    """), {"id": kptcl_id}).mappings().all()

    return {
        "ms_logbook_id": ms_logbook_id,
        "module": "kptcl_hsn",
        "master": master,
        "entries": entries
    }





@router.post("/")
def create_kptcl_hsn_master(
    payload: KPTCLHSNMasterCreate,
    db: Session = Depends(get_db)
):
    query = text("""
        INSERT INTO kptcl_hsn_master (
            station_name,
            station_incharge,
            shift,
            start_time,
            log_date,
            document_number,
            status,

            billing_kwh_rdg,
            billing_kvah_rdg,
            monthly_avg_pf,
            monthly_avg_kva,

               ,created_at,created_by ,updated_at ,updated_by

        )
        VALUES (
            :station_name,
            :station_incharge,
            :shift,
            :start_time,
            :log_date,
            :document_number,
            :status,

            :billing_kwh_rdg,
            :billing_kvah_rdg,
            :monthly_avg_pf,
            :monthly_avg_kva,

,:created_at,:created_by ,:updated_at ,:updated_by
        )
        RETURNING kptcl_hsn_id
    """)

    result = db.execute(query, payload.dict())
    db.commit()

    return {
        "message": "KPTCL HSN Master created successfully",
        "kptcl_hsn_id": result.scalar()
    }


# =====================================================
# PUT API – UPDATE MASTER
# =====================================================

@router.put("/{kptcl_hsn_id}")
def update_kptcl_hsn_master(
    kptcl_hsn_id: int,
    payload: KPTCLHSNMasterUpdate,
    db: Session = Depends(get_db)
):
    query = text("""
        UPDATE kptcl_hsn_master
        SET
            station_name = :station_name,
            station_incharge = :station_incharge,
            shift = :shift,
            start_time = :start_time,
            log_date = :log_date,
            document_number = :document_number,
            status = :status,

            billing_kwh_rdg = :billing_kwh_rdg,
            billing_kvah_rdg = :billing_kvah_rdg,
            monthly_avg_pf = :monthly_avg_pf,
            monthly_avg_kva = :monthly_avg_kva,

            ,created_at =:created_at ,created_by =:created_by ,updated_at =:updated_at ,updated_by=:updated_by
        WHERE kptcl_hsn_id = :kptcl_hsn_id
    """)

    params = payload.dict()
    params["kptcl_hsn_id"] = kptcl_hsn_id

    result = db.execute(query, params)
    db.commit()

    if result.rowcount == 0:
        raise HTTPException(status_code=404, detail="KPTCL HSN master record not found")

    return {"message": "KPTCL HSN Master updated successfully"}


# =====================================================
# DELETE API – DELETE MASTER
# =====================================================

@router.delete("/{kptcl_hsn_id}")
def delete_kptcl_hsn_master(
    kptcl_hsn_id: int,
    db: Session = Depends(get_db)
):
    query = text("""
        DELETE FROM kptcl_hsn_master
        WHERE kptcl_hsn_id = :kptcl_hsn_id
    """)

    result = db.execute(query, {"kptcl_hsn_id": kptcl_hsn_id})
    db.commit()

    if result.rowcount == 0:
        raise HTTPException(status_code=404, detail="KPTCL HSN master record not found")

    return {"message": "KPTCL HSN Master deleted successfully"}
