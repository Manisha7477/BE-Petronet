from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from typing import Optional
from sqlalchemy import text
from sqlalchemy.orm import Session
from datetime import date, datetime, time

from app.database import get_db
from app.utils.access_service import validate_token

router = APIRouter(
    prefix="/cp-reading-ner-master",
    tags=["CP Reading NER Master"]
)

# =====================================================
# SCHEMAS (Inside router as requested)
# =====================================================

class CPReadingNERMasterCreate(BaseModel):
    station: Optional[str]
    station_in_charge: Optional[str]
    shift: Optional[str]
    start_time: Optional[time]
    log_date: Optional[date]
    status: Optional[str]
    document_number: Optional[str]
    created_at : Optional[datetime] = None
    created_by :Optional[int] = None
    updated_at: Optional[datetime] = None
    updated_by: Optional[int] = None

class CPReadingNERMasterUpdate(CPReadingNERMasterCreate):
    pass


# =====================================================
# POST API – CREATE MASTER
# =====================================================

@router.post("/",dependencies=[Depends(validate_token)])
def create_cp_reading_ner_master(
    payload: CPReadingNERMasterCreate,
    db: Session = Depends(get_db)
):
    query = text("""
        INSERT INTO cp_reading_ner_master (
            station,
            station_in_charge,
            shift,
            start_time,
            log_date,
            status,
            document_number   ,created_at,created_by ,updated_at ,updated_by

        )
        VALUES (
            :station,
            :station_in_charge,
            :shift,
            :start_time,
            :log_date,
            :status,
            :document_number,:created_at,:created_by ,:updated_at ,:updated_by

        )
        RETURNING cp_ner_id
    """)

    result = db.execute(query, payload.dict())
    db.commit()

    return {
        "message": "CP Reading NER Master created successfully",
        "cp_ner_id": result.scalar()
    }


# =====================================================
# PUT API – UPDATE MASTER
# =====================================================

@router.put("/{cp_ner_id}",dependencies=[Depends(validate_token)])
def update_cp_reading_ner_master(
    cp_ner_id: int,
    payload: CPReadingNERMasterUpdate,
    db: Session = Depends(get_db)
):
    query = text("""
        UPDATE cp_reading_ner_master
        SET
            station = :station,
            station_in_charge = :station_in_charge,
            shift = :shift,
            start_time = :start_time,
            log_date = :log_date,
            status = :status,
            document_number = :document_number
                             ,created_at =:created_at ,created_by =:created_by ,updated_at =:updated_at ,updated_by=:updated_by

        WHERE cp_ner_id = :cp_ner_id
                 
    """)

    params = payload.dict()
    params["cp_ner_id"] = cp_ner_id

    result = db.execute(query, params)
    db.commit()

    if result.rowcount == 0:
        raise HTTPException(status_code=404, detail="NER master record not found")

    return {"message": "CP Reading NER Master updated successfully"}


# =====================================================
# DELETE API – DELETE MASTER
# =====================================================

@router.delete("/{cp_ner_id}",dependencies=[Depends(validate_token)])
def delete_cp_reading_ner_master(
    cp_ner_id: int,
    db: Session = Depends(get_db)
):
    query = text("""
        DELETE FROM cp_reading_ner_master
        WHERE cp_ner_id = :cp_ner_id
    """)

    result = db.execute(query, {"cp_ner_id": cp_ner_id})
    db.commit()

    if result.rowcount == 0:
        raise HTTPException(status_code=404, detail="NER master record not found")

    return {"message": "CP Reading NER Master deleted successfully"}
