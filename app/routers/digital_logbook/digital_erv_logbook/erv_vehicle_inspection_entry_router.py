# app/routers/erv_vehicle_inspection_router.py
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.digital_logbook.digital_erv_logbook.erv_vehicle_inspection_entry_schema import (
    ERVVehicleInspectionCreate,
    ERVVehicleInspectionUpdate
)
from app.crud.digital_logbook.digital_erv_logbook.erv_vehicle_inspection_entry_crud import (
    create_erv_vehicle_inspection,
    update_erv_vehicle_inspection,
    delete_erv_vehicle_inspection
)

router = APIRouter(
    prefix="/erv-vehicle-inspection",
    tags=["ERV Vehicle Inspection"],dependencies=[Depends(validate_token)]
)
from app.utils.access_service import validate_token


@router.post("/")
def create_erv_vehicle_inspection_api(
    payload: ERVVehicleInspectionCreate,
    db: Session = Depends(get_db)
):
    evi_id = create_erv_vehicle_inspection(db, payload)
    return {
        "message": "ERV vehicle inspection log created successfully",
        "evi_id": evi_id
    }


@router.put("/{evi_id}")
def update_erv_vehicle_inspection_api(
    evi_id: int,
    payload: ERVVehicleInspectionUpdate,
    db: Session = Depends(get_db)
):
    updated = update_erv_vehicle_inspection(db, evi_id, payload)
    if not updated:
        raise HTTPException(
            status_code=400,
            detail="No fields provided for update"
        )

    return {"message": "ERV vehicle inspection log updated successfully"}


@router.delete("/{evi_id}")
def delete_erv_vehicle_inspection_api(
    evi_id: int,
    db: Session = Depends(get_db)
):
    deleted = delete_erv_vehicle_inspection(db, evi_id)
    if not deleted:
        raise HTTPException(
            status_code=404,
            detail="ERV vehicle inspection log not found"
        )

    return {"message": "ERV vehicle inspection log deleted successfully"}
