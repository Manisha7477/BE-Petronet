# app/routers/mfm_shutdown_detail_router.py
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.digital_logbook.digital_mfm_logbook.mfm_shutdown_detail_dsk_schema import (
    MFMShutdownDetailCreate,
    MFMShutdownDetailUpdate
)
from app.crud.digital_logbook.digital_mfm_logbook.mfm_shutdown_detail_dsk_crud import (
    create_mfm_shutdown_detail,
    update_mfm_shutdown_detail,
    delete_mfm_shutdown_detail
)
from app.utils.access_service import validate_token

router = APIRouter(
    prefix="/mfm-shutdown-detail",
    tags=["MFM Shutdown Detail"],dependencies=[Depends(validate_token)]
)


@router.post("/")
def create_mfm_shutdown_detail_api(
    payload: MFMShutdownDetailCreate,
    db: Session = Depends(get_db)
):
    shutdown_id = create_mfm_shutdown_detail(db, payload)
    return {
        "message": "MFM shutdown detail created successfully",
        "mfm_shutdown_id": shutdown_id
    }


@router.put("/{mfm_shutdown_id}")
def update_mfm_shutdown_detail_api(
    mfm_shutdown_id: int,
    payload: MFMShutdownDetailUpdate,
    db: Session = Depends(get_db)
):
    updated = update_mfm_shutdown_detail(db, mfm_shutdown_id, payload)
    if not updated:
        raise HTTPException(
            status_code=400,
            detail="No fields provided for update"
        )

    return {"message": "MFM shutdown detail updated successfully"}


@router.delete("/{mfm_shutdown_id}")
def delete_mfm_shutdown_detail_api(
    mfm_shutdown_id: int,
    db: Session = Depends(get_db)
):
    deleted = delete_mfm_shutdown_detail(db, mfm_shutdown_id)
    if not deleted:
        raise HTTPException(
            status_code=404,
            detail="MFM shutdown detail not found"
        )

    return {"message": "MFM shutdown detail deleted successfully"}
