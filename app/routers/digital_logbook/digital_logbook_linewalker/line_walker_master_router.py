from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import text
from sqlalchemy.orm import Session
from app.crud.digital_logbook.digital_logbook_linewalker.line_walker_master_crud import create_line_walker_master, delete_line_walker_master, update_line_walker_master
from app.database import get_db
from app.schemas.digital_logbook.digital_logbook_linewalker.line_walker_master_schemas import LineWalkerMasterCreate, LineWalkerMasterUpdate
from app.utils.access_service import validate_token


router = APIRouter(
    prefix="/line-walker-master",
    tags=["Line Walker Master"],dependencies=[Depends(validate_token)]
)

@router.get("/line-walker/{ms_logbook_id}")
def get_line_walker_log(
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

    # 2️⃣ Extract line_walker_id
    line_walker_id = shift["line_walker_id"]

    if not line_walker_id:
        return {
            "ms_logbook_id": ms_logbook_id,
            "module": "line_walker",
            "message": "Line Walker report not created for this shift",
            "line_walker": None
        }

    # 3️⃣ Fetch Line Walker master
    master_sql = text("""
        SELECT *
        FROM line_walker_master
        WHERE line_walker_id = :line_walker_id
    """)

    master = db.execute(
        master_sql,
        {"line_walker_id": line_walker_id}
    ).mappings().first()

    if not master:
        return {
            "ms_logbook_id": ms_logbook_id,
            "module": "line_walker",
            "message": "Line Walker master record missing",
            "line_walker": None
        }

    # 4️⃣ Fetch Line Walker entries
    entry_sql = text("""
        SELECT *
        FROM line_walker_entry
        WHERE line_walker_id = :line_walker_id
        ORDER BY start_time
    """)

    entries = db.execute(
        entry_sql,
        {"line_walker_id": line_walker_id}
    ).mappings().all()

    # 5️⃣ Fetch Supervisor entries
    supervisor_sql = text("""
        SELECT *
        FROM supervisor_entry
        WHERE line_walker_id = :line_walker_id
        ORDER BY sl_no
    """)

    supervisors = db.execute(
        supervisor_sql,
        {"line_walker_id": line_walker_id}
    ).mappings().all()

    # 6️⃣ Final response
    return {
        "ms_logbook_id": ms_logbook_id,
        "module": "line_walker",
        "line_walker": {
            "master": master,
            "walker_entries": entries,
            "supervisor_entries": supervisors
        }
    }

@router.post("/")
def create_master(payload: LineWalkerMasterCreate, db: Session = Depends(get_db)):
    return {"line_walker_id": create_line_walker_master(db, payload)}


@router.put("/{line_walker_id}")
def update_master(
    line_walker_id: int,
    payload: LineWalkerMasterUpdate,
    db: Session = Depends(get_db)
):
    update_line_walker_master(db, line_walker_id, payload)
    return {"message": "Updated successfully"}


@router.delete("/{line_walker_id}")
def delete_master(line_walker_id: int, db: Session = Depends(get_db)):
    delete_line_walker_master(db, line_walker_id)
    return {"message": "Deleted successfully"}
