from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from app.crud.permit_management.composit_permit.composite_electrical_energization_permit import get_all_composite_electrical_energization_permits, get_composite_electrical_energization_permit_by_id
from app.database import get_db
from app.schemas.permit_management.composit_permit.composite_electrical_energization_permit import CompositeElectricalEnergizationPermitSchema


router = APIRouter(
    prefix="/composite-electrical-energization-permit",
    tags=["Composite Electrical Energization Permit"]
)


@router.get(
    "",
    response_model=List[CompositeElectricalEnergizationPermitSchema]
)
def read_all_composite_electrical_energization_permits(
    db: Session = Depends(get_db)
):
    """
    Get all composite electrical energization permits (all columns)
    """
    return get_all_composite_electrical_energization_permits(db)


@router.get(
    "/{ceep_id}",
    response_model=CompositeElectricalEnergizationPermitSchema
)
def read_composite_electrical_energization_permit_by_id(
    ceep_id: int,
    db: Session = Depends(get_db)
):
    """
    Get composite electrical energization permit by ceep_id (all columns)
    """
    data = get_composite_electrical_energization_permit_by_id(db, ceep_id)

    if not data:
        raise HTTPException(
            status_code=404,
            detail="Composite Electrical Energization Permit not found"
        )

    return data
