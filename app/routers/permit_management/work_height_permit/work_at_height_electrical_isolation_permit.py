from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from app.crud.permit_management.work_height_permit.work_at_height_electrical_isolation_permit import get_all_work_at_height_electrical_isolation_permits, get_work_at_height_electrical_isolation_permit_by_id
from app.database import get_db
from app.schemas.permit_management.work_height_permit.work_at_height_electrical_isolation_permit import WorkAtHeightElectricalIsolationPermitSchema

router = APIRouter(
    prefix="/work-at-height-electrical-isolation-permit",
    tags=["Work At Height Electrical Isolation Permit"]
)


@router.get(
    "",
    response_model=List[WorkAtHeightElectricalIsolationPermitSchema]
)
def read_all_work_at_height_electrical_isolation_permits(
    db: Session = Depends(get_db)
):
    return get_all_work_at_height_electrical_isolation_permits(db)


@router.get(
    "/{whpis_id}",
    response_model=WorkAtHeightElectricalIsolationPermitSchema
)
def read_work_at_height_electrical_isolation_permit_by_id(
    whpis_id: int,
    db: Session = Depends(get_db)
):
    data = get_work_at_height_electrical_isolation_permit_by_id(db, whpis_id)

    if not data:
        raise HTTPException(
            status_code=404,
            detail="Work At Height Electrical Isolation Permit not found"
        )

    return data
