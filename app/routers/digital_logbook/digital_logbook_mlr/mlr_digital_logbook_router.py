from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.crud.digital_logbook.digital_logbook_mlr.mlr_digital_logbook_crud import create_mlr_logbook, delete_mlr_logbook, update_mlr_logbook
from app.database import get_db
from app.schemas.digital_logbook.digital_logbook_mlr.mlr_digital_logbook_schemas import MlrDigitalLogBookCreate, MlrDigitalLogBookUpdate

from app.utils.access_service import validate_token

router = APIRouter(
    prefix="/mlr-logbook",
    tags=["MLR Digital Logbook"],dependencies=[Depends(validate_token)]
)


@router.post("/", response_model=dict)
def create_logbook(payload: MlrDigitalLogBookCreate, db: Session = Depends(get_db)):
    logbook_id = create_mlr_logbook(db, payload)
    return {
        "message": "MLR logbook created successfully",
        "mlr_logbook_id": logbook_id
    }


@router.put("/{logbook_id}", response_model=dict)
def update_logbook(
    logbook_id: int,
    payload: MlrDigitalLogBookUpdate,
    db: Session = Depends(get_db)
):
    update_mlr_logbook(db, logbook_id, payload)
    return {"message": "MLR logbook updated successfully"}


@router.delete("/{logbook_id}", response_model=dict)
def delete_logbook(logbook_id: int, db: Session = Depends(get_db)):
    delete_mlr_logbook(db, logbook_id)
    return {"message": "MLR logbook deleted successfully"}
