# app/routers/tank_10kl_ffe_router.py
from datetime import date, datetime
import os
import uuid
from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from sqlalchemy.orm import Session

from app.database import get_db
from app.routers.UserAuthR2 import make_download_url
from app.schemas.digital_logbook.digital_10K_tank.tank_10kl_ffe_master_schema import (
    Tank10KLFfeCreate,
    Tank10KLFfeUpdate
)
from app.crud.digital_logbook.digital_10K_tank.tank_10kl_ffe_master_crud import (
    create_tank_10kl_ffe,
    update_tank_10kl_ffe,
    delete_tank_10kl_ffe
)
from app.utils.access_service import validate_token

router = APIRouter(
    prefix="/tank-10kl-ffe",
    tags=["Tank 10KL FFE"]
)

from fastapi import UploadFile, HTTPException


BASE_DIR = "files/digital/tank_10"
def save_signature_file(file: UploadFile | None) -> str | None:
    if not file:
        return None

    os.makedirs(BASE_DIR, exist_ok=True)

    if file.content_type not in ("image/png", "image/jpeg"):
        raise HTTPException(status_code=400, detail="Invalid file type")

    filename = f"{uuid.uuid4()}_{file.filename}"
    file_path = os.path.join(BASE_DIR, filename)

    with open(file_path, "wb") as buffer:
        buffer.write(file.file.read())

    return file_path


@router.post("/",dependencies=[Depends(validate_token)]
)
async def create_tank_10kl_ffe_api(
    station: str = Form(None),
    station_in_charge: str = Form(None),
    shift: str = Form(None),
    start_time: datetime = Form(None),
    entry_date: date = Form(None),
    status: str = Form(None),

    name_shift_a: str = Form(None),
    name_shift_b: str = Form(None),
    name_shift_c: str = Form(None),
    name_station_incharge: str = Form(None),

    created_at:datetime= Form(None),
    created_by :int= Form(None),
    updated_at:datetime= Form(None),
    updated_by: int = Form(None),
    db: Session = Depends(get_db)
):
    payload = Tank10KLFfeCreate(
        station=station,
        station_in_charge=station_in_charge,
        shift=shift,
        start_time=start_time,
        entry_date=entry_date,
        status=status,

        # 🚫 signatures removed
        sign_shift_a=None,
        sign_shift_b=None,
        sign_shift_c=None,
        sign_station_incharge=None,
        created_at =created_at ,
        created_by =created_by ,
        updated_at =updated_at ,
        updated_by =updated_by ,
        name_shift_a=name_shift_a,
        name_shift_b=name_shift_b,
        name_shift_c=name_shift_c,
        name_station_incharge=name_station_incharge
    )

    tank_ffe_id = create_tank_10kl_ffe(db, payload)

    return {
        "message": "Tank 10KL FFE record created successfully",
        "tank_ffe_id": tank_ffe_id
    }

@router.put("/{tank_ffe_id}",dependencies=[Depends(validate_token)]
)
async def update_tank_10kl_ffe_api(
    tank_ffe_id: int,

    station: str = Form(None),
    station_in_charge: str = Form(None),
    shift: str = Form(None),
    start_time: datetime = Form(None),
    entry_date: date = Form(None),
    status: str = Form(None),

    name_shift_a: str = Form(None),
    name_shift_b: str = Form(None),
    name_shift_c: str = Form(None),
    name_station_incharge: str = Form(None),
    created_at:datetime= Form(None),
    created_by :int= Form(None),
    updated_at:datetime= Form(None),
    updated_by: int = Form(None),
    db: Session = Depends(get_db)
):
    update_data = {
        "station": station,
        "station_in_charge": station_in_charge,
        "shift": shift,
        "start_time": start_time,
        "entry_date": entry_date,
        "status": status,
        "created_at" :created_at ,
        "created_by" :created_by ,
        "updated_at":updated_at ,
        "updated_by" :updated_by ,
        "name_shift_a": name_shift_a,
        "name_shift_b": name_shift_b,
        "name_shift_c": name_shift_c,
        "name_station_incharge": name_station_incharge
    }

    updated = update_tank_10kl_ffe(db, tank_ffe_id, update_data)

    if not updated:
        raise HTTPException(status_code=400, detail="No fields provided for update")

    return {"message": "Tank 10KL FFE record updated successfully"}

@router.put("/{tank_ffe_id}/sign/shift-a",dependencies=[Depends(validate_token)]
)
async def upload_shift_a_signature(
    tank_ffe_id: int,
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    path = save_signature_file(file)

    updated = update_tank_10kl_ffe(
        db,
        tank_ffe_id,
        {"sign_shift_a": path}
    )

    if not updated:
        raise HTTPException(status_code=404, detail="Record not found")

    return {"message": "Shift A signature uploaded successfully"}


@router.put("/{tank_ffe_id}/sign/shift-b",dependencies=[Depends(validate_token)]
)
async def upload_shift_b_signature(
    tank_ffe_id: int,
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    path = save_signature_file(file)

    update_tank_10kl_ffe(db, tank_ffe_id, {"sign_shift_b": path})
    return {"message": "Shift B signature uploaded successfully"}
@router.put("/{tank_ffe_id}/sign/shift-c",dependencies=[Depends(validate_token)]
)
async def upload_shift_c_signature(
    tank_ffe_id: int,
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    path = save_signature_file(file)

    update_tank_10kl_ffe(db, tank_ffe_id, {"sign_shift_c": path})
    return {"message": "Shift C signature uploaded successfully"}
@router.put("/{tank_ffe_id}/sign/station-incharge",dependencies=[Depends(validate_token)]
)
async def upload_station_incharge_signature(
    tank_ffe_id: int,
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    path = save_signature_file(file)

    update_tank_10kl_ffe(db, tank_ffe_id, {"sign_station_incharge": path})
    return {"message": "Station In-charge signature uploaded successfully"}


@router.delete("/{tank_ffe_id}",dependencies=[Depends(validate_token)]
)
def delete_tank_10kl_ffe_api(
    tank_ffe_id: int,
    db: Session = Depends(get_db)
):
    deleted = delete_tank_10kl_ffe(db, tank_ffe_id)
    if not deleted:
        raise HTTPException(
            status_code=404,
            detail="Tank 10KL FFE record not found"
        )

    return {"message": "Tank 10KL FFE record deleted successfully"}
from sqlalchemy.sql import text

# -----------------------------
# GET Tank 10KL FFE (MASTER + ENTRIES)
# -----------------------------
@router.get("/{tank_ffe_id}",dependencies=[Depends(validate_token)]
)
def get_tank_10kl_ffe(
    tank_ffe_id: int,
    db: Session = Depends(get_db)
):
    # =============================
    # MASTER (SELECT *)
    # =============================
    master_sql = text("""
        SELECT *
        FROM tank_10kl_ffe_master
        WHERE tank_ffe_id = :tank_ffe_id
    """)

    master_row = db.execute(
        master_sql,
        {"tank_ffe_id": tank_ffe_id}
    ).mappings().first()

    if not master_row:
        raise HTTPException(
            status_code=404,
            detail="Tank 10KL FFE record not found"
        )

    # 🚨 CRITICAL: convert ONCE and NEVER overwrite
    master: dict = dict(master_row)

    # =============================
    # ENTRIES (SELECT *)
    # =============================
    entries_sql = text("""
        SELECT *
        FROM tank_10kl_ffe_entry
        WHERE master_id = :tank_ffe_id
        ORDER BY created_at ASC
    """)

    entries_rows = db.execute(
        entries_sql,
        {"tank_ffe_id": tank_ffe_id}
    ).mappings().all()

    # convert RowMapping → dict (safe, optional but consistent)
    entries = [dict(row) for row in entries_rows]

    # =============================
    # Convert signatures → download URLs
    # =============================
    for field in ("sign_shift_a", "sign_shift_b", "sign_shift_c"):
        value = master.get(field)
        if value:
            master[field] = make_download_url(value)

    return {
        "master": master,
        "entries": entries
    }


