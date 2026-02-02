# app/routers/mfm_accounting_dkn_router.py
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.digital_logbook.digital_mfm_accounting.mfm_accounting_dkn_schema import (
    MFMAccountingDKNCreate,
    MFMAccountingDKNUpdate
)
from app.crud.digital_logbook.digital_mfm_accounting.mfm_accounting_dkn_crud import (
    create_mfm_accounting_dkn,
    update_mfm_accounting_dkn,
    delete_mfm_accounting_dkn
)
from app.utils.access_service import validate_token

router = APIRouter(
    prefix="/mfm-accounting-dkn",
    tags=["MFM Accounting DKN"],dependencies=[Depends(validate_token)]
)


@router.post("/")
def create_mfm_accounting_dkn_api(
    payload: MFMAccountingDKNCreate,
    db: Session = Depends(get_db)
):
    rec_id = create_mfm_accounting_dkn(db, payload)
    return {
        "message": "MFM Accounting DKN record created successfully",
        "mfm_acc_dkn_id": rec_id
    }


@router.put("/{mfm_acc_dkn_id}")
def update_mfm_accounting_dkn_api(
    mfm_acc_dkn_id: int,
    payload: MFMAccountingDKNUpdate,
    db: Session = Depends(get_db)
):
    updated = update_mfm_accounting_dkn(db, mfm_acc_dkn_id, payload)
    if not updated:
        raise HTTPException(status_code=400, detail="No fields provided for update")

    return {"message": "MFM Accounting DKN record updated successfully"}


@router.delete("/{mfm_acc_dkn_id}")
def delete_mfm_accounting_dkn_api(
    mfm_acc_dkn_id: int,
    db: Session = Depends(get_db)
):
    deleted = delete_mfm_accounting_dkn(db, mfm_acc_dkn_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="MFM Accounting DKN record not found")

    return {"message": "MFM Accounting DKN record deleted successfully"}
