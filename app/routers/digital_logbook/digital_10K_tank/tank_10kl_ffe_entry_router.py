# app/routers/tank_10kl_ffe_entry_router.py
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.digital_logbook.digital_10K_tank.tank_10kl_ffe_entry_schema import (
    Tank10KLFfeEntryCreate,
    Tank10KLFfeEntryUpdate
)
from app.crud.digital_logbook.digital_10K_tank.tank_10kl_ffe_entry_crud import (
    create_tank_10kl_ffe_entry,
    update_tank_10kl_ffe_entry,
    delete_tank_10kl_ffe_entry
)
from app.utils.access_service import validate_token

router = APIRouter(
    prefix="/tank-10kl-ffe-entry",
    tags=["Tank 10KL FFE Entry"]
)


@router.post("/",    dependencies=[Depends(validate_token)]
)
def create_tank_10kl_ffe_entry_api(
    payload: Tank10KLFfeEntryCreate,
    db: Session = Depends(get_db)
):
    entry_id = create_tank_10kl_ffe_entry(db, payload)
    return {
        "message": "Tank 10KL FFE entry created successfully",
        "tank_ffe_entry_id": entry_id
    }


@router.put("/{tank_ffe_entry_id}",dependencies=[Depends(validate_token)]
)
def update_tank_10kl_ffe_entry_api(
    tank_ffe_entry_id: int,
    payload: Tank10KLFfeEntryUpdate,
    db: Session = Depends(get_db)
):
    updated = update_tank_10kl_ffe_entry(db, tank_ffe_entry_id, payload)
    if not updated:
        raise HTTPException(
            status_code=400,
            detail="No fields provided for update"
        )

    return {"message": "Tank 10KL FFE entry updated successfully"}


@router.delete("/{tank_ffe_entry_id}",dependencies=[Depends(validate_token)]
)
def delete_tank_10kl_ffe_entry_api(
    tank_ffe_entry_id: int,
    db: Session = Depends(get_db)
):
    deleted = delete_tank_10kl_ffe_entry(db, tank_ffe_entry_id)
    if not deleted:
        raise HTTPException(
            status_code=404,
            detail="Tank 10KL FFE entry not found"
        )

    return {"message": "Tank 10KL FFE entry deleted successfully"}
