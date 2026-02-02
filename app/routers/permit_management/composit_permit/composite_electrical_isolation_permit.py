from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from app.crud.permit_management.composit_permit.composite_electrical_isolation_permit import get_all_composite_electrical_isolation_permits, get_composite_electrical_isolation_permit_by_id
from app.database import get_db
from app.schemas.permit_management.composit_permit.composite_electrical_isolation_permit import CompositeElectricalIsolationPermitSchema


router = APIRouter(
    prefix="/composite-electrical-isolation-permit",
    tags=["Composite Electrical Isolation Permit"]
)


@router.get(
    "",
    response_model=List[CompositeElectricalIsolationPermitSchema]
)
def read_all_composite_electrical_isolation_permits(
    db: Session = Depends(get_db)
):
    """
    Get all composite electrical isolation permits (all columns)
    """
    return get_all_composite_electrical_isolation_permits(db)


@router.get(
    "/{ceip_id}",
    response_model=CompositeElectricalIsolationPermitSchema
)
def read_composite_electrical_isolation_permit_by_id(
    ceip_id: int,
    db: Session = Depends(get_db)
):
    """
    Get composite electrical isolation permit by ceip_id (all columns)
    """
    data = get_composite_electrical_isolation_permit_by_id(db, ceip_id)

    if not data:
        raise HTTPException(
            status_code=404,
            detail="Composite Electrical Isolation Permit not found"
        )

    return data
