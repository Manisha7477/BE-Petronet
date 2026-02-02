from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.digital_logbook.digital_fire.fire_engine_test_master_schemas import (
    FireEngineTestMasterCreate,
    FireEngineTestMasterUpdate,
)
from app.crud.digital_logbook.digital_fire import fire_engine_test_master_crud as crud
from app.utils.access_service import validate_token

router = APIRouter(
    prefix="/fire-engine-test",
    tags=["Fire Engine Test Master"],dependencies=[Depends(validate_token)]
)
@router.get("/fire-engine-test/{ms_logbook_id}")
def get_fire_engine_test(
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

    # 2️⃣ Extract fire_id
    fire_id = shift["fire_id"]

    if not fire_id:
        return {
            "ms_logbook_id": ms_logbook_id,
            "module": "fire_engine_test",
            "message": "Fire Engine Test not created for this shift",
            "fire_engine_test": None
        }

    # 3️⃣ Fetch fire engine test master
    master_sql = text("""
        SELECT *
        FROM fire_engine_test_master
        WHERE fire_id = :fire_id
    """)

    master = db.execute(
        master_sql,
        {"fire_id": fire_id}
    ).mappings().first()

    if not master:
        return {
            "ms_logbook_id": ms_logbook_id,
            "module": "fire_engine_test",
            "message": "Fire Engine Test master record missing",
            "fire_engine_test": None
        }

    # 4️⃣ Fetch fire engine test entries
    entry_sql = text("""
        SELECT *
        FROM fire_engine_test_entry
        WHERE master_id = :fire_id
        ORDER BY entry_date, time_start
    """)

    entries = db.execute(
        entry_sql,
        {"fire_id": fire_id}
    ).mappings().all()

    # 5️⃣ Final response
    return {
        "ms_logbook_id": ms_logbook_id,
        "module": "fire_engine_test",
        "fire_engine_test": {
            "master": master,
            "entries": entries
        }
    }


@router.post("", status_code=status.HTTP_201_CREATED)
def create_fire_engine_test(
    payload: FireEngineTestMasterCreate,
    db: Session = Depends(get_db)
):
    return crud.create_fire_engine_test(db, payload)


@router.get("/{fire_id}")
def get_fire_engine_test(
    fire_id: int,
    db: Session = Depends(get_db)
):
    data = crud.get_fire_engine_test_by_id(db, fire_id)
    if not data:
        raise HTTPException(status_code=404, detail="Record not found")
    return data


@router.put("/{fire_id}")
def update_fire_engine_test(
    fire_id: int,
    payload: FireEngineTestMasterUpdate,
    db: Session = Depends(get_db)
):
    data = crud.update_fire_engine_test(db, fire_id, payload)
    if not data:
        raise HTTPException(status_code=404, detail="Record not found")
    return data


@router.delete("/{fire_id}")
def delete_fire_engine_test(
    fire_id: int,
    db: Session = Depends(get_db)
):
    result = crud.delete_fire_engine_test(db, fire_id)
    if not result:
        raise HTTPException(status_code=404, detail="Record not found")

    return {"message": "Record deleted successfully"}
