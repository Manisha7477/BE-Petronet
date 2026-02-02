from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from typing import Optional
from sqlalchemy import text
from sqlalchemy.orm import Session
from datetime import date, datetime, time

from app.database import get_db
from app.utils.access_service import validate_token

router = APIRouter(
    prefix="/kptcl-ner-master",
    tags=["KPTCL NER Master"],dependencies=[Depends(validate_token)]
)

# =====================================================
# SCHEMAS (Inside router as requested)
# =====================================================

class KPTCLNERMasterCreate(BaseModel):
    station_name: Optional[str]
    station_incharge: Optional[str]
    shift: Optional[str]
    start_time: Optional[time]
    log_date: Optional[date]
    document_number: Optional[str]
    status: Optional[str]

    created_at : Optional[datetime] = None
    created_by :Optional[int] = None
    updated_at: Optional[datetime] = None
    updated_by: Optional[int] = None

class KPTCLNERMasterUpdate(KPTCLNERMasterCreate):
    pass


# =====================================================
# POST API – CREATE MASTER
# =====================================================
@router.get("/logbook/kptcl/ner/{ms_logbook_id}")
def get_kptcl_ner(ms_logbook_id: int, db: Session = Depends(get_db)):
    shift = db.execute(text("""
        SELECT * FROM logbook_shift_master
        WHERE ms_logbook_id = :id
    """), {"id": ms_logbook_id}).mappings().first()

    if not shift:
        raise HTTPException(404, "Shift master not found")

    kptcl_id = shift["kptcl_ner_id"]
    if not kptcl_id:
        return {
            "ms_logbook_id": ms_logbook_id,
            "module": "kptcl_ner",
            "message": "KPTCL NER not created",
            "data": None
        }

    master = db.execute(text("""
        SELECT * FROM kptcl_ner_master
        WHERE kptcl_ner_id = :id
    """), {"id": kptcl_id}).mappings().first()

    entries = db.execute(text("""
        SELECT * FROM kptcl_ner_entry
        WHERE master_id = :id
        ORDER BY reading_date, reading_time
    """), {"id": kptcl_id}).mappings().all()

    return {
        "ms_logbook_id": ms_logbook_id,
        "module": "kptcl_ner",
        "master": master,
        "entries": entries
    }


@router.post("/")
def create_kptcl_ner_master(
    payload: KPTCLNERMasterCreate,
    db: Session = Depends(get_db)
):
    query = text("""
        INSERT INTO kptcl_ner_master (
            station_name,
            station_incharge,
            shift,
            start_time,
            log_date,
            document_number,
            status
   ,created_at,created_by ,updated_at ,updated_by
        )
        VALUES (
            :station_name,
            :station_incharge,
            :shift,
            :start_time,
            :log_date,
            :document_number,
            :status,:created_at,:created_by ,:updated_at ,:updated_by

        )
        RETURNING kptcl_ner_id
    """)

    result = db.execute(query, payload.dict())
    db.commit()

    return {
        "message": "KPTCL NER Master created successfully",
        "kptcl_ner_id": result.scalar()
    }


# =====================================================
# PUT API – UPDATE MASTER
# =====================================================

@router.put("/{kptcl_ner_id}")
def update_kptcl_ner_master(
    kptcl_ner_id: int,
    payload: KPTCLNERMasterUpdate,
    db: Session = Depends(get_db)
):
    query = text("""
        UPDATE kptcl_ner_master
        SET
            station_name = :station_name,
            station_incharge = :station_incharge,
            shift = :shift,
            start_time = :start_time,
            log_date = :log_date,
            document_number = :document_number,
            status = :status
                             ,created_at =:created_at ,created_by =:created_by ,updated_at =:updated_at ,updated_by=:updated_by

        WHERE kptcl_ner_id = :kptcl_ner_id
    """)

    params = payload.dict()
    params["kptcl_ner_id"] = kptcl_ner_id

    result = db.execute(query, params)
    db.commit()

    if result.rowcount == 0:
        raise HTTPException(status_code=404, detail="KPTCL NER master record not found")

    return {"message": "KPTCL NER Master updated successfully"}


# =====================================================
# DELETE API – DELETE MASTER
# =====================================================

@router.delete("/{kptcl_ner_id}")
def delete_kptcl_ner_master(
    kptcl_ner_id: int,
    db: Session = Depends(get_db)
):
    query = text("""
        DELETE FROM kptcl_ner_master
        WHERE kptcl_ner_id = :kptcl_ner_id
    """)

    result = db.execute(query, {"kptcl_ner_id": kptcl_ner_id})
    db.commit()

    if result.rowcount == 0:
        raise HTTPException(status_code=404, detail="KPTCL NER master record not found")

    return {"message": "KPTCL NER Master deleted successfully"}
