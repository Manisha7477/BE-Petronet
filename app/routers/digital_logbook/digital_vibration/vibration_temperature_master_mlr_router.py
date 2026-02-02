from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from typing import Optional
from sqlalchemy import text
from sqlalchemy.orm import Session
from datetime import date, datetime, time

from app.database import get_db
from app.utils.access_service import validate_token

router = APIRouter(
    prefix="/vibration-temperature-master",
    tags=["Vibration & Temperature Master"],dependencies=[Depends(validate_token)]
)

# =====================================================
# SCHEMAS (ALL FIELDS)
# =====================================================

class VibrationTemperatureMasterCreate(BaseModel):
    # Header
    station: Optional[str]
    station_in_charge: Optional[str]
    shift: Optional[str]
    start_time: Optional[time]
    logbook_date: Optional[date]

    # Shift signatures
    shift_engineer_a_name: Optional[str]
    shift_engineer_a_signature: Optional[str]

    technician_c_name: Optional[str]
    technician_c_signature: Optional[str]

    shift_engineer_b_name: Optional[str]
    shift_engineer_b_signature: Optional[str]

    # System
    created_at : Optional[datetime] = None
    created_by :Optional[int] = None
    updated_at: Optional[datetime] = None
    updated_by: Optional[int] = None

class VibrationTemperatureMasterUpdate(VibrationTemperatureMasterCreate):
    pass


# =====================================================
# POST — CREATE MASTER
# =====================================================

@router.post("/")
def create_vibration_temperature_master(
    payload: VibrationTemperatureMasterCreate,
    db: Session = Depends(get_db)
):
    query = text("""
        INSERT INTO vibration_temperature_master_mlr (
            station,
            station_in_charge,
            shift,
            start_time,
            logbook_date,

            shift_engineer_a_name,
            shift_engineer_a_signature,

            technician_c_name,
            technician_c_signature,

            shift_engineer_b_name,
            shift_engineer_b_signature   ,created_at,created_by ,updated_at ,updated_by

        )
        VALUES (
            :station,
            :station_in_charge,
            :shift,
            :start_time,
            :logbook_date,

            :shift_engineer_a_name,
            :shift_engineer_a_signature,

            :technician_c_name,
            :technician_c_signature,

            :shift_engineer_b_name,
            :shift_engineer_b_signature,:created_at,:created_by ,:updated_at ,:updated_by

        )
        RETURNING vtm_id
    """)

    result = db.execute(query, payload.dict())
    db.commit()

    return {
        "message": "Vibration & temperature master created successfully",
        "vtm_id": result.scalar()
    }


# =====================================================
# PUT — FULL UPDATE (ALL FIELDS)
# =====================================================

@router.put("/{vtm_id}")
def update_vibration_temperature_master(
    vtm_id: int,
    payload: VibrationTemperatureMasterUpdate,
    db: Session = Depends(get_db)
):
    params = payload.dict()
    params["id"] = vtm_id

    query = text("""
        UPDATE vibration_temperature_master_mlr
        SET
            station = :station,
            station_in_charge = :station_in_charge,
            shift = :shift,
            start_time = :start_time,
            logbook_date = :logbook_date,

            shift_engineer_a_name = :shift_engineer_a_name,
            shift_engineer_a_signature = :shift_engineer_a_signature,

            technician_c_name = :technician_c_name,
            technician_c_signature = :technician_c_signature,

            shift_engineer_b_name = :shift_engineer_b_name,
            shift_engineer_b_signature = :shift_engineer_b_signature,

            created_by = :created_by,
            updated_at = NOW()
        WHERE vtm_id = :id
    """)

    result = db.execute(query, params)
    db.commit()

    if result.rowcount == 0:
        raise HTTPException(
            status_code=404,
            detail="Vibration & temperature master not found"
        )

    return {"message": "Vibration & temperature master updated successfully"}


# =====================================================
# DELETE
# =====================================================

@router.delete("/{vtm_id}")
def delete_vibration_temperature_master(
    vtm_id: int,
    db: Session = Depends(get_db)
):
    result = db.execute(
        text("""
            DELETE FROM vibration_temperature_master_mlr
            WHERE vtm_id = :id
        """),
        {"id": vtm_id}
    )
    db.commit()

    if result.rowcount == 0:
        raise HTTPException(
            status_code=404,
            detail="Vibration & temperature master not found"
        )

    return {"message": "Vibration & temperature master deleted successfully"}
