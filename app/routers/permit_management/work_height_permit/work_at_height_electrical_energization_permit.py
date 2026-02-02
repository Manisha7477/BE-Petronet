from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from app.crud.permit_management.work_height_permit.work_at_height_electrical_energization_permit import get_all_work_at_height_electrical_energization_permits, get_work_at_height_electrical_energization_permit_by_id
from app.database import get_db
from app.schemas.permit_management.work_height_permit.work_at_height_electrical_energization_permit import WorkAtHeightElectricalEnergizationPermitSchema

router = APIRouter(
    prefix="/work-at-height-electrical-energization-permit",
    tags=["Work At Height Electrical Energization Permit"]
)


@router.get(
    "",
    response_model=List[WorkAtHeightElectricalEnergizationPermitSchema]
)
def read_all_work_at_height_electrical_energization_permits(
    db: Session = Depends(get_db)
):
    return get_all_work_at_height_electrical_energization_permits(db)


@router.get(
    "/{whpep_id}",
    response_model=WorkAtHeightElectricalEnergizationPermitSchema
)
def read_work_at_height_electrical_energization_permit_by_id(
    whpep_id: int,
    db: Session = Depends(get_db)
):
    data = get_work_at_height_electrical_energization_permit_by_id(db, whpep_id)

    if not data:
        raise HTTPException(
            status_code=404,
            detail="Work At Height Electrical Energization Permit not found"
        )

    return data
