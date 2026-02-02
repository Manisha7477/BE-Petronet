from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import text
from app.crud.digital_logbook.geo_fencing.access_control_service import create_access_control, update_access_control
from app.database import get_db
from app.schemas.digital_logbook.geo_fencing.common import AccessControlCreateSchema, AccessControlResponseSchema, AccessControlUpdateSchema

router = APIRouter(
    prefix="/access-control",
    tags=["Access Control (IP / Geo) ( creat for ip and lat long for all station)"]
)

@router.post(
    "/access-control",
    response_model=AccessControlResponseSchema
)
def create_rule(payload: AccessControlCreateSchema, db=Depends(get_db)):
    return create_access_control(db, payload)

@router.put(
    "/{rule_id}",
    response_model=AccessControlResponseSchema,
    summary="Update IP / Geo access rule"
)
def update_rule(
    rule_id: int,
    payload: AccessControlUpdateSchema,
    db=Depends(get_db)
):
    try:
        return update_access_control(db, rule_id, payload)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
