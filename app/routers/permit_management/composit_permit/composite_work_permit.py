from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.crud.permit_management.composit_permit.composite_work_permit import get_all_cwp, get_cwp_by_id
from app.database import get_db


router = APIRouter(
    prefix="/composite-work-permit",
    tags=["Composite Work Permit"]
)


@router.get("")
def read_all_composite_work_permits(
    db: Session = Depends(get_db)
):
    """
    Get all composite work permits (all columns)
    """
    return get_all_cwp(db)


@router.get("/{cwp_id}")
def read_composite_work_permit_by_id(
    cwp_id: int,
    db: Session = Depends(get_db)
):
    """
    Get composite work permit by cwp_id (all columns)
    """
    data = get_cwp_by_id(db, cwp_id)

    if not data:
        raise HTTPException(
            status_code=404,
            detail="Composite Work Permit not found"
        )

    return data
