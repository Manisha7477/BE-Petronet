from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from typing import Optional
from sqlalchemy import text
from sqlalchemy.orm import Session
from datetime import date, datetime, time

from app.database import get_db
from app.utils.access_service import validate_token

router = APIRouter(
    prefix="/daily-sampling-entry",
    tags=["Daily Sampling Entry"],dependencies=[Depends(validate_token)]
)

# =====================================================
# SCHEMAS (Inside router as requested)
# =====================================================

class DailySamplingEntryCreate(BaseModel):
    master_id: Optional[int]
    sr_no: Optional[int]
    date: Optional[date]
    sample_time: Optional[time]

    product: Optional[str]
    batch_no: Optional[str]
    tank: Optional[str]
    position: Optional[str]
    appearance: Optional[str]
    colour: Optional[str]

    density: Optional[str]
    kinematic_viscosity: Optional[str]
    density_at_15c: Optional[str]
    qc_density: Optional[str]
    difference: Optional[str]

    drawn_by: Optional[str]
    reason_for_sample_testing: Optional[str]

    disposal_date: Optional[date] # type: ignore
    disposed_by: Optional[str]
    org_sign: Optional[str]

    created_at : Optional[datetime] = None
    created_by :Optional[int] = None
    updated_at: Optional[datetime] = None
    updated_by: Optional[int] = None

class DailySamplingEntryUpdate(DailySamplingEntryCreate):
    pass


# =====================================================
# POST API – CREATE ENTRY
# =====================================================
@router.get("/daily-sampling/{ms_logbook_id}")
def get_daily_sampling(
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

    # 2️⃣ Extract sampling_id
    sampling_id = shift["sampling_id"]

    if not sampling_id:
        return {
            "ms_logbook_id": ms_logbook_id,
            "module": "daily_sampling",
            "message": "Daily Sampling not created for this shift",
            "daily_sampling": None
        }

    # 3️⃣ Fetch sampling master
    master_sql = text("""
        SELECT *
        FROM daily_sampling_master
        WHERE sampling_id = :sampling_id
    """)

    master = db.execute(
        master_sql,
        {"sampling_id": sampling_id}
    ).mappings().first()

    if not master:
        return {
            "ms_logbook_id": ms_logbook_id,
            "module": "daily_sampling",
            "message": "Daily Sampling master record missing",
            "daily_sampling": None
        }

    # 4️⃣ Fetch sampling entries
    entry_sql = text("""
        SELECT *
        FROM daily_sampling_entry
        WHERE master_id = :sampling_id
        ORDER BY sr_no, date, sample_time
    """)

    entries = db.execute(
        entry_sql,
        {"sampling_id": sampling_id}
    ).mappings().all()

    # 5️⃣ Final response
    return {
        "ms_logbook_id": ms_logbook_id,
        "module": "daily_sampling",
        "daily_sampling": {
            "master": master,
            "entries": entries
        }
    }

@router.post("/")
def create_daily_sampling_entry(
    payload: DailySamplingEntryCreate,
    db: Session = Depends(get_db)
):
    query = text("""
        INSERT INTO daily_sampling_entry (
            master_id, sr_no, date, sample_time,

            product, batch_no, tank, position, appearance, colour,
            density, kinematic_viscosity, density_at_15c, qc_density, difference,
            drawn_by, reason_for_sample_testing,
            disposal_date, disposed_by, org_sign
       
                    ,created_at,created_by ,updated_at ,updated_by
 )
        VALUES (
            :master_id, :sr_no, :date, :sample_time,

            :product, :batch_no, :tank, :position, :appearance, :colour,
            :density, :kinematic_viscosity, :density_at_15c, :qc_density, :difference,
            :drawn_by, :reason_for_sample_testing,
            :disposal_date, :disposed_by, :org_sign
        ,:created_at,:created_by ,:updated_at ,:updated_by

                 )
        RETURNING sampling_entry_id
    """)

    result = db.execute(query, payload.dict())
    db.commit()

    return {
        "message": "Daily Sampling Entry created successfully",
        "sampling_entry_id": result.scalar()
    }


# =====================================================
# PUT API – UPDATE ENTRY
# =====================================================

@router.put("/{entry_id}")
def update_daily_sampling_entry(
    entry_id: int,
    payload: DailySamplingEntryUpdate,
    db: Session = Depends(get_db)
):
    query = text("""
        UPDATE daily_sampling_entry
        SET
            master_id = :master_id,
            sr_no = :sr_no,
            date = :date,
            sample_time = :sample_time,

            product = :product,
            batch_no = :batch_no,
            tank = :tank,
            position = :position,
            appearance = :appearance,
            colour = :colour,

            density = :density,
            kinematic_viscosity = :kinematic_viscosity,
            density_at_15c = :density_at_15c,
            qc_density = :qc_density,
            difference = :difference,

            drawn_by = :drawn_by,
            reason_for_sample_testing = :reason_for_sample_testing,

            disposal_date = :disposal_date,
            disposed_by = :disposed_by,
            org_sign = :org_sign
                             ,created_at =:created_at ,created_by =:created_by ,updated_at =:updated_at ,updated_by=:updated_by

        WHERE sampling_entry_id = :entry_id
    """)

    params = payload.dict()
    params["entry_id"] = entry_id

    result = db.execute(query, params)
    db.commit()

    if result.rowcount == 0:
        raise HTTPException(status_code=404, detail="Daily sampling entry not found")

    return {"message": "Daily Sampling Entry updated successfully"}


# =====================================================
# DELETE API – DELETE ENTRY
# =====================================================

@router.delete("/{entry_id}")
def delete_daily_sampling_entry(
    entry_id: int,
    db: Session = Depends(get_db)
):
    query = text("""
        DELETE FROM daily_sampling_entry
        WHERE sampling_entry_id = :entry_id
    """)

    result = db.execute(query, {"entry_id": entry_id})
    db.commit()

    if result.rowcount == 0:
        raise HTTPException(status_code=404, detail="Daily sampling entry not found")

    return {"message": "Daily Sampling Entry deleted successfully"}
