from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from typing import Optional
from sqlalchemy import text
from sqlalchemy.orm import Session
from datetime import date, datetime, time

from app.database import get_db
from app.utils.access_service import validate_token

router = APIRouter(
    prefix="/pressure-log-master",
    tags=["Pressure Log Master"],dependencies=[Depends(validate_token)]
)

# =====================================================
# SCHEMAS (ALL FIELDS)
# =====================================================

class PressureLogMasterCreate(BaseModel):
    logbook_ref_no: Optional[str]
    station_name: Optional[str]
    station_incharge: Optional[str]

    shift: Optional[str]
    log_date: Optional[date]
    start_time: Optional[time]

    # Shift A
    shift_a_technician_name: Optional[str]
    shift_a_technician_signature: Optional[str]
    shift_a_engineer_name: Optional[str]
    shift_a_engineer_signature: Optional[str]

    # Shift B
    shift_b_technician_name: Optional[str]
    shift_b_technician_signature: Optional[str]
    shift_b_engineer_name: Optional[str]
    shift_b_engineer_signature: Optional[str]

    # Shift C
    shift_c_technician_name: Optional[str]
    shift_c_technician_signature: Optional[str]
    shift_c_engineer_name: Optional[str]
    shift_c_engineer_signature: Optional[str]

    is_closed: Optional[bool]
    created_at : Optional[datetime] = None
    created_by :Optional[int] = None
    updated_at: Optional[datetime] = None
    updated_by: Optional[int] = None

class PressureLogMasterUpdate(PressureLogMasterCreate):
    pass


# =====================================================
# POST — CREATE MASTER
# =====================================================
@router.get("/pressure/{ms_logbook_id}")
def get_pressure_logbook(
    ms_logbook_id: int,
    db: Session = Depends(get_db)
):
    # 1️⃣ Fetch shift master
    shift_sql = text("""
        SELECT *
        FROM logbook_shift_master
        WHERE ms_logbook_id = :ms_logbook_id
    """)

    shift = db.execute(
        shift_sql,
        {"ms_logbook_id": ms_logbook_id}
    ).mappings().first()

    if not shift:
        raise HTTPException(
            status_code=404,
            detail="Logbook shift master not found"
        )

    # 2️⃣ Extract pressure_id
    pressure_id = shift["pressure_id"]

    if not pressure_id:
        return {
            "ms_logbook_id": ms_logbook_id,
            "module": "pressure",
            "message": "Pressure log not created for this shift",
            "pressure": None
        }

    # 3️⃣ Fetch pressure master
    pressure_master_sql = text("""
        SELECT *
        FROM pressure_log_master
        WHERE pressure_id = :pressure_id
    """)

    pressure_master = db.execute(
        pressure_master_sql,
        {"pressure_id": pressure_id}
    ).mappings().first()

    if not pressure_master:
        return {
            "ms_logbook_id": ms_logbook_id,
            "module": "pressure",
            "message": "Pressure master record missing",
            "pressure": None
        }

    # 4️⃣ Fetch pressure entries
    pressure_entries_sql = text("""
        SELECT *
        FROM pressure_log_entry
        WHERE pressure_id = :pressure_id
        ORDER BY entry_date, entry_time
    """)

    pressure_entries = db.execute(
        pressure_entries_sql,
        {"pressure_id": pressure_id}
    ).mappings().all()

    # 5️⃣ Final response
    return {
        "ms_logbook_id": ms_logbook_id,
        "module": "pressure",
        "pressure": {
            "master": pressure_master,
            "entries": pressure_entries
        }
    }
@router.post("/")
def create_pressure_log_master(
    payload: PressureLogMasterCreate,
    db: Session = Depends(get_db)
):
    query = text("""
        INSERT INTO pressure_log_master (
            logbook_ref_no,
            station_name,
            station_incharge,

            shift,
            log_date,
            start_time,

            shift_a_technician_name,
            shift_a_technician_signature,
            shift_a_engineer_name,
            shift_a_engineer_signature,

            shift_b_technician_name,
            shift_b_technician_signature,
            shift_b_engineer_name,
            shift_b_engineer_signature,

            shift_c_technician_name,
            shift_c_technician_signature,
            shift_c_engineer_name,
            shift_c_engineer_signature,

            is_closed   ,created_at,created_by ,updated_at ,updated_by

        )
        VALUES (
            :logbook_ref_no,
            :station_name,
            :station_incharge,

            :shift,
            :log_date,
            :start_time,

            :shift_a_technician_name,
            :shift_a_technician_signature,
            :shift_a_engineer_name,
            :shift_a_engineer_signature,

            :shift_b_technician_name,
            :shift_b_technician_signature,
            :shift_b_engineer_name,
            :shift_b_engineer_signature,

            :shift_c_technician_name,
            :shift_c_technician_signature,
            :shift_c_engineer_name,
            :shift_c_engineer_signature,

            :is_closed
,:created_at,:created_by ,:updated_at ,:updated_by
        )
        RETURNING pressure_id
    """)

    result = db.execute(query, payload.dict())
    db.commit()

    return {
        "message": "Pressure Log Master created successfully",
        "pressure_id": result.scalar()
    }


# =====================================================
# PUT — FULL UPDATE (ALL FIELDS)
# =====================================================

@router.put("/{pressure_id}")
def update_pressure_log_master(
    pressure_id: int,
    payload: PressureLogMasterUpdate,
    db: Session = Depends(get_db)
):
    params = payload.dict()
    params["id"] = pressure_id

    query = text("""
        UPDATE pressure_log_master
        SET
            logbook_ref_no = :logbook_ref_no,
            station_name = :station_name,
            station_incharge = :station_incharge,

            shift = :shift,
            log_date = :log_date,
            start_time = :start_time,

            shift_a_technician_name = :shift_a_technician_name,
            shift_a_technician_signature = :shift_a_technician_signature,
            shift_a_engineer_name = :shift_a_engineer_name,
            shift_a_engineer_signature = :shift_a_engineer_signature,

            shift_b_technician_name = :shift_b_technician_name,
            shift_b_technician_signature = :shift_b_technician_signature,
            shift_b_engineer_name = :shift_b_engineer_name,
            shift_b_engineer_signature = :shift_b_engineer_signature,

            shift_c_technician_name = :shift_c_technician_name,
            shift_c_technician_signature = :shift_c_technician_signature,
            shift_c_engineer_name = :shift_c_engineer_name,
            shift_c_engineer_signature = :shift_c_engineer_signature,

            is_closed = :is_closed ,created_at =:created_at ,created_by =:created_by ,updated_at =:updated_at ,updated_by=:updated_by

        WHERE pressure_id = :id
    """)

    result = db.execute(query, params)
    db.commit()

    if result.rowcount == 0:
        raise HTTPException(
            status_code=404,
            detail="Pressure Log Master not found"
        )

    return {"message": "Pressure Log Master updated successfully"}


# =====================================================
# DELETE
# =====================================================

@router.delete("/{pressure_id}")
def delete_pressure_log_master(
    pressure_id: int,
    db: Session = Depends(get_db)
):
    result = db.execute(
        text("""
            DELETE FROM pressure_log_master
            WHERE pressure_id = :id
        """),
        {"id": pressure_id}
    )
    db.commit()

    if result.rowcount == 0:
        raise HTTPException(
            status_code=404,
            detail="Pressure Log Master not found"
        )

    return {"message": "Pressure Log Master deleted successfully"}
