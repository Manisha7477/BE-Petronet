from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from typing import Optional
from sqlalchemy import text
from sqlalchemy.orm import Session
from datetime import date, datetime, time

from app.database import get_db
from app.utils.access_service import validate_token

router = APIRouter(
    prefix="/daily-sampling-master",
    tags=["Daily Sampling Master"],dependencies=[Depends(validate_token)]
)

# =====================================================
# SCHEMAS (Inside router as requested)
# =====================================================

class DailySamplingMasterCreate(BaseModel):
    document_number: Optional[str]
    station: Optional[str]
    station_in_charge: Optional[str]
    shift: Optional[str]
    start_time: Optional[time]
    log_date: Optional[date]
    status: Optional[str]
    created_at : Optional[datetime] = None
    created_by :Optional[int] = None
    updated_at: Optional[datetime] = None
    updated_by: Optional[int] = None

class DailySamplingMasterUpdate(DailySamplingMasterCreate):
    pass


# =====================================================
# POST API – CREATE MASTER
# =====================================================

@router.post("/")
def create_daily_sampling_master(
    payload: DailySamplingMasterCreate,
    db: Session = Depends(get_db)
):
    query = text("""
        INSERT INTO daily_sampling_master (
            document_number,
            station,
            station_in_charge,
            shift,
            start_time,
            log_date,
            status
                    ,created_at,created_by ,updated_at ,updated_by

        )
        VALUES (
            :document_number,
            :station,
            :station_in_charge,
            :shift,
            :start_time,
            :log_date,
            :status
                 ,:created_at,:created_by ,:updated_at ,:updated_by

        )
        RETURNING sampling_id
    """)

    result = db.execute(query, payload.dict())
    db.commit()

    return {
        "message": "Daily Sampling Master created successfully",
        "sampling_id": result.scalar()
    }


# =====================================================
# PUT API – UPDATE MASTER
# =====================================================

@router.put("/{sampling_id}")
def update_daily_sampling_master(
    sampling_id: int,
    payload: DailySamplingMasterUpdate,
    db: Session = Depends(get_db)
):
    query = text("""
        UPDATE daily_sampling_master
        SET
            document_number = :document_number,
            station = :station,
            station_in_charge = :station_in_charge,
            shift = :shift,
            start_time = :start_time,
            log_date = :log_date,
            status = :status
                             ,created_at =:created_at ,created_by =:created_by ,updated_at =:updated_at ,updated_by=:updated_by

        WHERE sampling_id = :sampling_id
    """)

    params = payload.dict()
    params["sampling_id"] = sampling_id

    result = db.execute(query, params)
    db.commit()

    if result.rowcount == 0:
        raise HTTPException(status_code=404, detail="Daily sampling master not found")

    return {"message": "Daily Sampling Master updated successfully"}


# =====================================================
# DELETE API – DELETE MASTER
# =====================================================

@router.delete("/{sampling_id}")
def delete_daily_sampling_master(
    sampling_id: int,
    db: Session = Depends(get_db)
):
    query = text("""
        DELETE FROM daily_sampling_master
        WHERE sampling_id = :sampling_id
    """)

    result = db.execute(query, {"sampling_id": sampling_id})
    db.commit()

    if result.rowcount == 0:
        raise HTTPException(status_code=404, detail="Daily sampling master not found")

    return {"message": "Daily Sampling Master deleted successfully"}
