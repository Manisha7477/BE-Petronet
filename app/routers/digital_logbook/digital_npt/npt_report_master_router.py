from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from typing import Optional
from sqlalchemy import text
from sqlalchemy.orm import Session
from datetime import date, datetime, time

from app.database import get_db
from app.utils.access_service import validate_token

router = APIRouter(
    prefix="/npt-report-master",
    tags=["NPT Report Master"],dependencies=[Depends(validate_token)]
)

# =====================================================
# SCHEMAS (ALL FIELDS)
# =====================================================

class NPTReportMasterCreate(BaseModel):
    station: Optional[str]
    station_in_charge: Optional[str]
    shift: Optional[str]
    start_time: Optional[time]
    logbook_date: Optional[date]
    created_at : Optional[datetime] = None
    created_by :Optional[int] = None
    updated_at: Optional[datetime] = None
    updated_by: Optional[int] = None

class NPTReportMasterUpdate(NPTReportMasterCreate):
    pass


# =====================================================
# POST — CREATE MASTER
# =====================================================

@router.post("/")
def create_npt_report_master(
    payload: NPTReportMasterCreate,
    db: Session = Depends(get_db)
):
    query = text("""
        INSERT INTO npt_report_master (
            station,
            station_in_charge,
            shift,
            start_time,
            logbook_date   ,created_at,created_by ,updated_at ,updated_by

        )
        VALUES (
            :station,
            :station_in_charge,
            :shift,
            :start_time,
            :logbook_date,:created_at,:created_by ,:updated_at ,:updated_by

        )
        RETURNING npt_id
    """)

    result = db.execute(query, payload.dict())
    db.commit()

    return {
        "message": "NPT Report Master created successfully",
        "npt_id": result.scalar()
    }


# =====================================================
# PUT — FULL UPDATE (ALL FIELDS)
# =====================================================

@router.put("/{npt_id}")
def update_npt_report_master(
    npt_id: int,
    payload: NPTReportMasterUpdate,
    db: Session = Depends(get_db)
):
    params = payload.dict()
    params["id"] = npt_id

    query = text("""
        UPDATE npt_report_master
        SET
            station = :station,
            station_in_charge = :station_in_charge,
            shift = :shift,
            start_time = :start_time,
            logbook_date = :logbook_date
             ,created_at =:created_at ,created_by =:created_by ,updated_at =:updated_at ,updated_by=:updated_by

        WHERE npt_id = :id
    """)

    result = db.execute(query, params)
    db.commit()

    if result.rowcount == 0:
        raise HTTPException(
            status_code=404,
            detail="NPT Report Master not found"
        )

    return {"message": "NPT Report Master updated successfully"}


# =====================================================
# DELETE
# =====================================================

@router.delete("/{npt_id}")
def delete_npt_report_master(
    npt_id: int,
    db: Session = Depends(get_db)
):
    result = db.execute(
        text("""
            DELETE FROM npt_report_master
            WHERE npt_id = :id
        """),
        {"id": npt_id}
    )
    db.commit()

    if result.rowcount == 0:
        raise HTTPException(
            status_code=404,
            detail="NPT Report Master not found"
        )

    return {"message": "NPT Report Master deleted successfully"}
