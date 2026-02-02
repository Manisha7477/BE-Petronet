from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from typing import Optional
from sqlalchemy import text
from sqlalchemy.orm import Session
from datetime import date, datetime, time

from app.database import get_db
from app.utils.access_service import validate_token

router = APIRouter(
    prefix="/cp-reading-mlr-master",
    tags=["CP Reading MLR Master"]
)

# =====================================================
# SCHEMAS (Inside router as requested)
# =====================================================

class CPReadingMLRMasterCreate(BaseModel):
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

class CPReadingMLRMasterUpdate(CPReadingMLRMasterCreate):
    pass


# =====================================================
# POST API – CREATE MASTER
# =====================================================

@router.post("/",dependencies=[Depends(validate_token)])
def create_cp_reading_mlr_master(
    payload: CPReadingMLRMasterCreate,
    db: Session = Depends(get_db)
):
    query = text("""
        INSERT INTO cp_reading_mlr_master (
            station,
            station_in_charge,
            shift,
            start_time,
            log_date,
            status
                    ,created_at,created_by ,updated_at ,updated_by

        )
        VALUES (
            :station,
            :station_in_charge,
            :shift,
            :start_time,
            :log_date,
            :status
                 ,:created_at,:created_by ,:updated_at ,:updated_by

        )
        RETURNING cp_mlr_id
    """)

    result = db.execute(query, payload.dict())
    db.commit()

    return {
        "message": "CP Reading MLR Master created successfully",
        "cp_mlr_id": result.scalar()
    }


# =====================================================
# PUT API – UPDATE MASTER
# =====================================================

@router.put("/{cp_mlr_id}",dependencies=[Depends(validate_token)])
def update_cp_reading_mlr_master(
    cp_mlr_id: int,
    payload: CPReadingMLRMasterUpdate,
    db: Session = Depends(get_db)
):
    query = text("""
        UPDATE cp_reading_mlr_master
        SET
            station = :station,
            station_in_charge = :station_in_charge,
            shift = :shift,
            start_time = :start_time,
            log_date = :log_date,
            status = :status
                             ,created_at =:created_at ,created_by =:created_by ,updated_at =:updated_at ,updated_by=:updated_by

        WHERE cp_mlr_id = :cp_mlr_id
    """)

    params = payload.dict()
    params["cp_mlr_id"] = cp_mlr_id

    result = db.execute(query, params)
    db.commit()

    if result.rowcount == 0:
        raise HTTPException(status_code=404, detail="MLR master record not found")

    return {"message": "CP Reading MLR Master updated successfully"}


# =====================================================
# DELETE API – DELETE MASTER
# =====================================================

@router.delete("/{cp_mlr_id}",dependencies=[Depends(validate_token)])
def delete_cp_reading_mlr_master(
    cp_mlr_id: int,
    db: Session = Depends(get_db)
):
    query = text("""
        DELETE FROM cp_reading_mlr_master
        WHERE cp_mlr_id = :cp_mlr_id
    """)

    result = db.execute(query, {"cp_mlr_id": cp_mlr_id})
    db.commit()

    if result.rowcount == 0:
        raise HTTPException(status_code=404, detail="MLR master record not found")

    return {"message": "CP Reading MLR Master deleted successfully"}
