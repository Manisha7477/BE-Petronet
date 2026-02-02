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
    prefix="/security-guard-report",
    tags=["Security Guard Report"],dependencies=[Depends(validate_token)]
)

# =====================================================
# SCHEMAS (Inside router as requested)
# =====================================================

class SecurityGuardReportCreate(BaseModel):
    # Header
    station_name: Optional[str]
    station_incharge_name: Optional[str]
    shift_code: Optional[str]
    shift_start_time: Optional[time]
    log_date: Optional[date]
    document_number: Optional[str]
    status: Optional[str]

    # Entry
    location_name: Optional[str]
    guard_shift: Optional[str]
    security_guard_name: Optional[str]

    duty_start_time: Optional[time]
    duty_end_time: Optional[time]

    battery_cp_volt: Optional[Decimal]
    battery_tel_volt: Optional[Decimal]

    power_status: Optional[str]
    report_details: Optional[str]
    officer_initials: Optional[str]

    # Footer
    critical_report: Optional[str]

    shift_a_signature: Optional[str]
    shift_a_name: Optional[str]

    shift_b_signature: Optional[str]
    shift_b_name: Optional[str]

    shift_c_signature: Optional[str]
    shift_c_name: Optional[str]

    station_incharge_signature: Optional[str]
    station_incharge_signed_name: Optional[str]

    # Audit

    created_at : Optional[datetime] = None
    created_by :Optional[int] = None
    updated_at: Optional[datetime] = None
    updated_by: Optional[int] = None

class SecurityGuardReportUpdate(SecurityGuardReportCreate):
    pass


# =====================================================
# POST API – CREATE REPORT
# =====================================================

@router.post("/")
def create_security_guard_report(
    payload: SecurityGuardReportCreate,
    db: Session = Depends(get_db)
):
    query = text("""
        INSERT INTO security_guard_report (
            station_name,
            station_incharge_name,
            shift_code,
            shift_start_time,
            log_date,
            document_number,
            status,

            location_name,
            guard_shift,
            security_guard_name,
            duty_start_time,
            duty_end_time,

            battery_cp_volt,
            battery_tel_volt,
            power_status,
            report_details,
            officer_initials,

            critical_report,

            shift_a_signature,
            shift_a_name,
            shift_b_signature,
            shift_b_name,
            shift_c_signature,
            shift_c_name,

            station_incharge_signature,
            station_incharge_signed_name   ,created_at,created_by ,updated_at ,updated_by

        )
        VALUES (
            :station_name,
            :station_incharge_name,
            :shift_code,
            :shift_start_time,
            :log_date,
            :document_number,
            :status,

            :location_name,
            :guard_shift,
            :security_guard_name,
            :duty_start_time,
            :duty_end_time,

            :battery_cp_volt,
            :battery_tel_volt,
            :power_status,
            :report_details,
            :officer_initials,

            :critical_report,

            :shift_a_signature,
            :shift_a_name,
            :shift_b_signature,
            :shift_b_name,
            :shift_c_signature,
            :shift_c_name,

            :station_incharge_signature,
            :station_incharge_signed_name,:created_at,:created_by ,:updated_at ,:updated_by

        )
        RETURNING security_guard_id
    """)

    result = db.execute(query, payload.dict())
    db.commit()

    return {
        "message": "Security Guard Report created successfully",
        "security_guard_id": result.scalar()
    }


# =====================================================
# PUT API – UPDATE REPORT
# =====================================================

@router.put("/{security_guard_id}")
def update_security_guard_report(
    security_guard_id: int,
    payload: SecurityGuardReportUpdate,
    db: Session = Depends(get_db)
):
    query = text("""
        UPDATE security_guard_report
        SET
            station_name = :station_name,
            station_incharge_name = :station_incharge_name,
            shift_code = :shift_code,
            shift_start_time = :shift_start_time,
            log_date = :log_date,
            document_number = :document_number,
            status = :status,

            location_name = :location_name,
            guard_shift = :guard_shift,
            security_guard_name = :security_guard_name,
            duty_start_time = :duty_start_time,
            duty_end_time = :duty_end_time,

            battery_cp_volt = :battery_cp_volt,
            battery_tel_volt = :battery_tel_volt,
            power_status = :power_status,
            report_details = :report_details,
            officer_initials = :officer_initials,

            critical_report = :critical_report,

            shift_a_signature = :shift_a_signature,
            shift_a_name = :shift_a_name,
            shift_b_signature = :shift_b_signature,
            shift_b_name = :shift_b_name,
            shift_c_signature = :shift_c_signature,
            shift_c_name = :shift_c_name,

            station_incharge_signature = :station_incharge_signature,
            station_incharge_signed_name = :station_incharge_signed_name ,created_at =:created_at ,created_by =:created_by ,updated_at =:updated_at ,updated_by=:updated_by

        WHERE security_guard_id = :security_guard_id
    """)

    params = payload.dict()
    params["security_guard_id"] = security_guard_id

    result = db.execute(query, params)
    db.commit()

    if result.rowcount == 0:
        raise HTTPException(status_code=404, detail="Security guard report not found")

    return {"message": "Security Guard Report updated successfully"}


# =====================================================
# DELETE API – DELETE REPORT
# =====================================================

@router.delete("/{security_guard_id}")
def delete_security_guard_report(
    security_guard_id: int,
    db: Session = Depends(get_db)
):
    query = text("""
        DELETE FROM security_guard_report
        WHERE security_guard_id = :security_guard_id
    """)

    result = db.execute(query, {"security_guard_id": security_guard_id})
    db.commit()

    if result.rowcount == 0:
        raise HTTPException(status_code=404, detail="Security guard report not found")

    return {"message": "Security Guard Report deleted successfully"}
