# app/routers/dg_250kva_router.py
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.digital_logbook.digital_dg_250kva.dg_250kva_master_schema import (
    DG250KVACreate,
    DG250KVAUpdate
)
from app.crud.digital_logbook.digital_dg_250kva.dg_250kva_master_crud import (
    create_dg_250kva,
    update_dg_250kva,
    delete_dg_250kva
)
from app.utils.access_service import validate_token

router = APIRouter(
    prefix="/dg-250kva",
    tags=["DG 250KVA"],dependencies=[Depends(validate_token)]
)


@router.post("/")
def create_dg_250kva_api(
    payload: DG250KVACreate,
    db: Session = Depends(get_db)
):
    dg_id = create_dg_250kva(db, payload)
    return {
        "message": "DG 250KVA master record created successfully",
        "dg_id": dg_id
    }


@router.put("/{dg_id}")
def update_dg_250kva_api(
    dg_id: int,
    payload: DG250KVAUpdate,
    db: Session = Depends(get_db)
):
    updated = update_dg_250kva(db, dg_id, payload)
    if not updated:
        raise HTTPException(
            status_code=400,
            detail="No fields provided for update"
        )

    return {"message": "DG 250KVA master record updated successfully"}


@router.delete("/{dg_id}")
def delete_dg_250kva_api(
    dg_id: int,
    db: Session = Depends(get_db)
):
    deleted = delete_dg_250kva(db, dg_id)
    if not deleted:
        raise HTTPException(
            status_code=404,
            detail="DG 250KVA master record not found"
        )

    return {"message": "DG 250KVA master record deleted successfully"}
