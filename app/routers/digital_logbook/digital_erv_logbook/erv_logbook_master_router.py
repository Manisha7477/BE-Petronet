# app/routers/erv_logbook_router.py
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.digital_logbook.digital_erv_logbook.erv_logbook_master_schema import (
    ErvLogbookCreate,
    ErvLogbookUpdate
)
from app.crud.digital_logbook.digital_erv_logbook.erv_logbook_master_crud import (
    create_erv_logbook,
    update_erv_logbook,
    delete_erv_logbook
)
from app.utils.access_service import validate_token

router = APIRouter(
    prefix="/erv-logbook",
    tags=["ERV Logbook"],dependencies=[Depends(validate_token)]
)


@router.post("/")
def create_erv_logbook_api(
    payload: ErvLogbookCreate,
    db: Session = Depends(get_db)
):
    erv_id = create_erv_logbook(db, payload)
    return {
        "message": "ERV logbook created successfully",
        "erv_id": erv_id
    }


@router.put("/{erv_id}")
def update_erv_logbook_api(
    erv_id: int,
    payload: ErvLogbookUpdate,
    db: Session = Depends(get_db)
):
    updated = update_erv_logbook(db, erv_id, payload)
    if not updated:
        raise HTTPException(
            status_code=400,
            detail="No fields provided for update"
        )

    return {"message": "ERV logbook updated successfully"}


@router.delete("/{erv_id}")
def delete_erv_logbook_api(
    erv_id: int,
    db: Session = Depends(get_db)
):
    deleted = delete_erv_logbook(db, erv_id)
    if not deleted:
        raise HTTPException(
            status_code=404,
            detail="ERV logbook not found"
        )

    return {"message": "ERV logbook deleted successfully"}
