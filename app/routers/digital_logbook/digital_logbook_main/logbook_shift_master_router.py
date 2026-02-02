from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.crud.digital_logbook.digital_logbook_main.logbook_shift_master_crud import create_shift_master, delete_shift_master, get_all_shift_masters, get_shift_master_by_id, update_shift_master
from app.database import get_db
from app.schemas.digital_logbook.digital_logbook_main.logbook_shift_master_schemas import LogbookShiftMasterCreate, LogbookShiftMasterUpdate
from app.utils.access_service import validate_token


router = APIRouter(
    prefix="/logbook-shift-master",
    tags=["Logbook Shift Master"],dependencies=[Depends(validate_token)]
)


@router.post("/", response_model=dict)
def create_master(payload: LogbookShiftMasterCreate, db: Session = Depends(get_db)):
    master_id = create_shift_master(db, payload)
    return {
        "message": "Shift master created successfully",
        "ms_logbook_id": master_id
    }


@router.put("/{master_id}", response_model=dict)
def update_master(
    master_id: int,
    payload: LogbookShiftMasterUpdate,
    db: Session = Depends(get_db)
):
    update_shift_master(db, master_id, payload)
    return {"message": "Shift master updated successfully"}


@router.delete("/{master_id}", response_model=dict)
def delete_master(master_id: int, db: Session = Depends(get_db)):
    delete_shift_master(db, master_id)
    return {"message": "Shift master deleted successfully"}




# ✅ GET BY ID
@router.get("/{master_id}", response_model=dict)
def get_master_by_id(master_id: int, db: Session = Depends(get_db)):
    data = get_shift_master_by_id(db, master_id)
    if not data:
        raise HTTPException(status_code=404, detail="Shift master not found")

    return {
        "message": "Shift master fetched successfully",
        "data": data
    }


# ✅ GET ALL
@router.get("/", response_model=dict)
def get_all_masters(db: Session = Depends(get_db)):
    data = get_all_shift_masters(db)
    return {
        "message": "Shift master list fetched successfully",
        "count": len(data),
        "data": data
    }