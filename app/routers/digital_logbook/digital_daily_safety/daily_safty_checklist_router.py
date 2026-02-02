from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.crud.digital_logbook.digital_daily_safety.daily_safty_checklist_crud import create_daily_safety_checklist, delete_daily_safety_checklist, update_daily_safety_checklist
from app.database import get_db
from app.schemas.digital_logbook.digital_daily_safety.daily_safty_checklist_schemas import DailySafetyChecklistCreate, DailySafetyChecklistUpdate
from app.utils.access_service import validate_token


router = APIRouter(
    prefix="/daily-safety-checklist",
    tags=["Daily Safety Checklist"]
)


@router.post("/",dependencies=[Depends(validate_token)])
def create_checklist(payload: DailySafetyChecklistCreate, db: Session = Depends(get_db)):
    dsc_id = create_daily_safety_checklist(db, payload)
    return {"message": "Checklist created", "dsc_id": dsc_id}


@router.put("/{dsc_id}",dependencies=[Depends(validate_token)])
def update_checklist(
    dsc_id: int,
    payload: DailySafetyChecklistUpdate,
    db: Session = Depends(get_db)
):
    update_daily_safety_checklist(db, dsc_id, payload)
    return {"message": "Checklist updated"}


@router.delete("/{dsc_id}",dependencies=[Depends(validate_token)])
def delete_checklist(dsc_id: int, db: Session = Depends(get_db)):
    delete_daily_safety_checklist(db, dsc_id)
    return {"message": "Checklist deleted"}


@router.get("/safety-checklist/{ms_logbook_id}")
def get_daily_safety_checklist(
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

    # 2️⃣ Extract dsc_id
    dsc_id = shift["dsc_id"]

    if not dsc_id:
        return {
            "ms_logbook_id": ms_logbook_id,
            "module": "daily_safety_checklist",
            "message": "Daily Safety Checklist not created for this shift",
            "safety_checklist": None
        }

    # 3️⃣ Fetch safety checklist master
    checklist_sql = text("""
        SELECT *
        FROM daily_safety_checklist
        WHERE dsc_id = :dsc_id
    """)

    checklist = db.execute(
        checklist_sql,
        {"dsc_id": dsc_id}
    ).mappings().first()

    if not checklist:
        return {
            "ms_logbook_id": ms_logbook_id,
            "module": "daily_safety_checklist",
            "message": "Safety checklist record missing",
            "safety_checklist": None
        }

    # 4️⃣ Final response
    return {
        "ms_logbook_id": ms_logbook_id,
        "module": "daily_safety_checklist",
        "safety_checklist": checklist
    }
