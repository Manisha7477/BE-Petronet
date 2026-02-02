from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from typing import Optional
from sqlalchemy import text
from sqlalchemy.orm import Session
from datetime import date, datetime, time

from app.database import get_db
from app.utils.access_service import validate_token

router = APIRouter(
    prefix="/npt-report-entry",
    tags=["NPT Report Entry"],dependencies=[Depends(validate_token)]
)

# =====================================================
# SCHEMAS (ALL FIELDS)
# =====================================================

class NPTReportEntryCreate(BaseModel):
    master_id: Optional[int]

    patrol_date: Optional[date]

    start_time: Optional[time]
    start_point: Optional[str]

    end_time: Optional[time]
    end_point: Optional[str]

    team_member: Optional[str]

    report_time: Optional[time]
    point_at_reporting_time: Optional[str]

    engg_sign: Optional[str]

    remarks: Optional[str]

    created_at : Optional[datetime] = None
    created_by :Optional[int] = None
    updated_at: Optional[datetime] = None
    updated_by: Optional[int] = None

class NPTReportEntryUpdate(NPTReportEntryCreate):
    pass


# =====================================================
# POST — CREATE ENTRY
# =====================================================

@router.post("/")
def create_npt_report_entry(
    payload: NPTReportEntryCreate,
    db: Session = Depends(get_db)
):
    query = text("""
        INSERT INTO npt_report_entry (
            master_id,

            patrol_date,

            start_time,
            start_point,

            end_time,
            end_point,

            team_member,

            report_time,
            point_at_reporting_time,

            engg_sign,

            remarks   ,created_at,created_by ,updated_at ,updated_by

        )
        VALUES (
            :master_id,

            :patrol_date,

            :start_time,
            :start_point,

            :end_time,
            :end_point,

            :team_member,

            :report_time,
            :point_at_reporting_time,

            :engg_sign,

            :remarks,:created_at,:created_by ,:updated_at ,:updated_by

        )
        RETURNING npe_id
    """)

    result = db.execute(query, payload.dict())
    db.commit()

    return {
        "message": "NPT Report Entry created successfully",
        "npe_id": result.scalar()
    }


# =====================================================
# PUT — FULL UPDATE (ALL FIELDS)
# =====================================================

@router.put("/{npe_id}")
def update_npt_report_entry(
    npe_id: int,
    payload: NPTReportEntryUpdate,
    db: Session = Depends(get_db)
):
    params = payload.dict()
    params["id"] = npe_id

    query = text("""
        UPDATE npt_report_entry
        SET
            master_id = :master_id,

            patrol_date = :patrol_date,

            start_time = :start_time,
            start_point = :start_point,

            end_time = :end_time,
            end_point = :end_point,

            team_member = :team_member,

            report_time = :report_time,
            point_at_reporting_time = :point_at_reporting_time,

            engg_sign = :engg_sign,

            remarks = :remarks ,created_at =:created_at ,created_by =:created_by ,updated_at =:updated_at ,updated_by=:updated_by

        WHERE npe_id = :id
    """)

    result = db.execute(query, params)
    db.commit()

    if result.rowcount == 0:
        raise HTTPException(
            status_code=404,
            detail="NPT Report Entry not found"
        )

    return {"message": "NPT Report Entry updated successfully"}


# =====================================================
# DELETE
# =====================================================

@router.delete("/{npe_id}")
def delete_npt_report_entry(
    npe_id: int,
    db: Session = Depends(get_db)
):
    result = db.execute(
        text("""
            DELETE FROM npt_report_entry
            WHERE npe_id = :id
        """),
        {"id": npe_id}
    )
    db.commit()

    if result.rowcount == 0:
        raise HTTPException(
            status_code=404,
            detail="NPT Report Entry not found"
        )

    return {"message": "NPT Report Entry deleted successfully"}
