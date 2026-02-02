from fastapi import APIRouter, Depends, UploadFile, File, Form
from sqlalchemy.orm import Session
from sqlalchemy.sql import text
import os, uuid

from app.database import get_db
from app.schemas.permit_management.work_at_height_schema import (
    WorkAtHeightPermitCreate,
    WorkAtHeightPermitUpdate
)
from app.crud.permit_management.work_at_height_crud import (
    create_work_at_height,
    update_work_at_height
)

router = APIRouter(
    prefix="/work-at-height",
    tags=["Work At Height Permit"]
)

UPLOAD_DIR = "files/work_at_height"


def _save_file(file: UploadFile, whp_id: int, name: str) -> str:
    os.makedirs(UPLOAD_DIR, exist_ok=True)
    ext = os.path.splitext(file.filename)[1]
    fname = f"whp_{whp_id}_{name}_{uuid.uuid4().hex}{ext}"
    path = os.path.join(UPLOAD_DIR, fname)

    with open(path, "wb") as f:
        f.write(file.file.read())

    return f"/files/work_at_height/{fname}"


# =================================================
# POST
# =================================================
@router.post("/", summary="Create Work At Height Permit")
def create_whp(
    payload: WorkAtHeightPermitCreate = Depends(),

    issuer_signature_file: UploadFile = File(None),
    receiver_signature_file: UploadFile = File(None),

    renewal_issuer_signature_file: UploadFile = File(None),
    renewal_receiver_signature_file: UploadFile = File(None),

    closure_issuer_signature_file: UploadFile = File(None),
    closure_receiver_signature_file: UploadFile = File(None),

    db: Session = Depends(get_db)
):
    result = create_work_at_height(db, payload)
    whp_id = result["whp_id"]

    updates = {}

    file_map = {
        "issuer_signature": issuer_signature_file,
        "receiver_signature": receiver_signature_file,
        "renewal_issuer_signature": renewal_issuer_signature_file,
        "renewal_receiver_signature": renewal_receiver_signature_file,
        "closure_issuer_signature": closure_issuer_signature_file,
        "closure_receiver_signature": closure_receiver_signature_file,
    }

    for col, file in file_map.items():
        if file:
            updates[col] = _save_file(file, whp_id, col)

    if updates:
        set_clause = ", ".join([f"{k} = :{k}" for k in updates])
        sql = text(f"""
            UPDATE work_at_height_permit
            SET {set_clause},
                updated_at = NOW()
            WHERE whp_id = :whp_id
        """)
        updates["whp_id"] = whp_id
        db.execute(sql, updates)
        db.commit()

    return {"whp_id": whp_id, **updates}


# =================================================
# PUT
# =================================================
@router.put("/{whp_id}", summary="Update Work At Height Permit")
def update_whp(
    whp_id: int,
    payload: WorkAtHeightPermitUpdate = Depends(),

    issuer_signature_file: UploadFile = File(None),
    receiver_signature_file: UploadFile = File(None),

    renewal_issuer_signature_file: UploadFile = File(None),
    renewal_receiver_signature_file: UploadFile = File(None),

    closure_issuer_signature_file: UploadFile = File(None),
    closure_receiver_signature_file: UploadFile = File(None),

    db: Session = Depends(get_db)
):
    update_work_at_height(db, whp_id, payload)

    updates = {}

    file_map = {
        "issuer_signature": issuer_signature_file,
        "receiver_signature": receiver_signature_file,
        "renewal_issuer_signature": renewal_issuer_signature_file,
        "renewal_receiver_signature": renewal_receiver_signature_file,
        "closure_issuer_signature": closure_issuer_signature_file,
        "closure_receiver_signature": closure_receiver_signature_file,
    }

    for col, file in file_map.items():
        if file:
            updates[col] = _save_file(file, whp_id, col)

    if updates:
        set_clause = ", ".join([f"{k} = :{k}" for k in updates])
        sql = text(f"""
            UPDATE work_at_height_permit
            SET {set_clause},
                updated_at = NOW()
            WHERE whp_id = :whp_id
        """)
        updates["whp_id"] = whp_id
        db.execute(sql, updates)
        db.commit()

    return {"whp_id": whp_id, **updates}
