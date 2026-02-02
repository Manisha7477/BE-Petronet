from datetime import date
from typing import List, Optional

from fastapi import (
    APIRouter, Depends, HTTPException,
    UploadFile, File, Form
)
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.claim.laptop_maintenance_reimbursement_schema import (
    LaptopMaintenanceReimbursementCreate,
    LaptopMaintenanceReimbursementUpdate,
    LaptopMaintenanceReimbursementResponse
)
from app.crud.claim.laptop_maintenance_reimbursement_crud import (
    create_laptop_maintenance_reimbursement,
    update_laptop_maintenance_reimbursement
)

router = APIRouter(
    prefix="/api/laptop-maintenance-reimbursement",
    tags=["Laptop Maintenance Reimbursement"]
)


# ---------- POST ----------
@router.post("/", response_model=LaptopMaintenanceReimbursementResponse)
def create_reimbursement(
    ra_claim_id: int = Form(...),

    date_of_purchase: Optional[str] = Form(None),
    date_of_claim: Optional[str] = Form(None),
    date_of_previous_claim: Optional[str] = Form(None),

    amount_claimed: Optional[float] = Form(None),
    annual_limit: Optional[float] = Form(None),
    eligible_amount: Optional[float] = Form(None),

    remarks: Optional[str] = Form(None),
    declaration_accepted: Optional[bool] = Form(None),
    status: Optional[str] = Form(None),
    created_by: Optional[int] = Form(None),

    documents: List[UploadFile] = File(None),
    db: Session = Depends(get_db)
):
    payload = LaptopMaintenanceReimbursementCreate(
        ra_claim_id=ra_claim_id,
        date_of_purchase=date_of_purchase,
        date_of_claim=date_of_claim,
        date_of_previous_claim=date_of_previous_claim,
        amount_claimed=amount_claimed,
        annual_limit=annual_limit,
        eligible_amount=eligible_amount,
        remarks=remarks,
        declaration_accepted=declaration_accepted,
        status=status,
        created_by=created_by
    )

    return create_laptop_maintenance_reimbursement(
        db=db,
        payload=payload,
        documents=documents
    )


# ---------- PUT ----------
@router.put("/{reimbursement_id}", response_model=LaptopMaintenanceReimbursementResponse)
def update_reimbursement(
    reimbursement_id: int,

    date_of_purchase: Optional[str] = Form(None),
    date_of_claim: Optional[str] = Form(None),
    date_of_previous_claim: Optional[str] = Form(None),

    amount_claimed: Optional[float] = Form(None),
    annual_limit: Optional[float] = Form(None),
    eligible_amount: Optional[float] = Form(None),

    remarks: Optional[str] = Form(None),

    updated_by_supervisor: Optional[date] = Form(None),
    updated_by_supervisor_name: Optional[str] = Form(None),
    supervisor_comment: Optional[str] = Form(None),

    # -------- HR --------
    updated_by_hr: Optional[date] = Form(None),
    updated_by_hr_name: Optional[str] = Form(None),
    hr_comment: Optional[str] = Form(None),

    # -------- Finance --------
    updated_by_finance: Optional[date] = Form(None),
    updated_by_finance_name: Optional[str] = Form(None),
    finance_comment: Optional[str] = Form(None),

    declaration_accepted: Optional[bool] = Form(None),
    status: Optional[str] = Form(None),
    updated_by: Optional[int] = Form(None),

    documents: List[UploadFile] = File(None),
    db: Session = Depends(get_db)
):
    payload = LaptopMaintenanceReimbursementUpdate(
        date_of_purchase=date_of_purchase,
        date_of_claim=date_of_claim,
        date_of_previous_claim=date_of_previous_claim,
        amount_claimed=amount_claimed,
        annual_limit=annual_limit,
        eligible_amount=eligible_amount,
        remarks=remarks,
        updated_by_supervisor=updated_by_supervisor,
        updated_by_supervisor_name=updated_by_supervisor_name,
        supervisor_comment=supervisor_comment,

        updated_by_hr=updated_by_hr,
        updated_by_hr_name=updated_by_hr_name,
        hr_comment=hr_comment,

        updated_by_finance=updated_by_finance,
        updated_by_finance_name=updated_by_finance_name,
        finance_comment=finance_comment,
        declaration_accepted=declaration_accepted,
        status=status,
        updated_by=updated_by
    )

    record = update_laptop_maintenance_reimbursement(
        db=db,
        reimbursement_id=reimbursement_id,
        payload=payload,
        documents=documents
    )

    if not record:
        raise HTTPException(
            status_code=404,
            detail="Laptop Maintenance Reimbursement not found"
        )

    return record
