# app/routers/mfm_accounting_hsn_router.py
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.digital_logbook.digital_mfm_accounting.mfm_accounting_hsn_schema import (
    MFMAccountingHSNCreate,
    MFMAccountingHSNUpdate
)
from app.crud.digital_logbook.digital_mfm_accounting.mfm_accounting_hsn_crud import (
    create_mfm_accounting_hsn,
    update_mfm_accounting_hsn,
    delete_mfm_accounting_hsn
)
from app.utils.access_service import validate_token


router = APIRouter(
    prefix="/mfm-accounting-hsn",
    tags=["MFM Accounting HSN"],dependencies=[Depends(validate_token)]
)


@router.post("/")
def create_mfm_accounting_hsn_api(
    payload: MFMAccountingHSNCreate,
    db: Session = Depends(get_db)
):
    hsn_id = create_mfm_accounting_hsn(db, payload)
    return {
        "message": "MFM Accounting HSN record created successfully",
        "mfm_acc_hsn_id": hsn_id
    }


@router.put("/{mfm_acc_hsn_id}")
def update_mfm_accounting_hsn_api(
    mfm_acc_hsn_id: int,
    payload: MFMAccountingHSNUpdate,
    db: Session = Depends(get_db)
):
    updated = update_mfm_accounting_hsn(db, mfm_acc_hsn_id, payload)
    if not updated:
        raise HTTPException(status_code=400, detail="No fields provided for update")

    return {"message": "MFM Accounting HSN record updated successfully"}


@router.delete("/{mfm_acc_hsn_id}")
def delete_mfm_accounting_hsn_api(
    mfm_acc_hsn_id: int,
    db: Session = Depends(get_db)
):
    deleted = delete_mfm_accounting_hsn(db, mfm_acc_hsn_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="MFM Accounting HSN record not found")

    return {"message": "MFM Accounting HSN record deleted successfully"}
