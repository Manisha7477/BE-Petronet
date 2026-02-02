from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from app.crud.permit_management.work_height_permit.work_at_height_permit import get_all_work_at_height_permits, get_work_at_height_permit_by_id
from app.database import get_db
from app.schemas.permit_management.work_height_permit.work_at_height_permit import WorkAtHeightPermitSchema

router = APIRouter(
    prefix="/work-at-height-permit",
    tags=["Work At Height Permit"]
)


@router.get(
    "",
    response_model=List[WorkAtHeightPermitSchema]
)
def read_all_work_at_height_permits(
    db: Session = Depends(get_db)
):
    return get_all_work_at_height_permits(db)


@router.get(
    "/{whp_id}",
    response_model=WorkAtHeightPermitSchema
)
def read_work_at_height_permit_by_id(
    whp_id: int,
    db: Session = Depends(get_db)
):
    data = get_work_at_height_permit_by_id(db, whp_id)

    if not data:
        raise HTTPException(
            status_code=404,
            detail="Work At Height Permit not found"
        )

    return data
