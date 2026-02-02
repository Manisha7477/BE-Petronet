from datetime import date
from typing import List, Optional

from fastapi import (
    APIRouter, Depends, HTTPException,
    UploadFile, File, Form
)
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.claim.furniture_rm_reimbursement_schema import (
    FurnitureRMReimbursementCreate,
    FurnitureRMReimbursementUpdate,
    FurnitureRMReimbursementResponse
)
from app.crud.claim.furniture_rm_reimbursement_crud import (
    create_furniture_rm_reimbursement,
    update_furniture_rm_reimbursement
)

router = APIRouter(
    prefix="/api/furniture-rm-reimbursement",
    tags=["Furniture RM Reimbursement"]
)


# ---------- POST ----------
@router.post("/", response_model=FurnitureRMReimbursementResponse)
def create_reimbursement(
    ra_claim_id: int = Form(...),
    furniture_name: Optional[str] = Form(None),
    claim_month_year: Optional[str] = Form(None),

    total_cost_under_policy: Optional[float] = Form(None),
    expenditure_claimed: Optional[float] = Form(None),
    maximum_eligible_amount: Optional[float] = Form(None),
    amount_claimed: Optional[float] = Form(None),
    eligible_amount: Optional[float] = Form(None),

    remarks: Optional[str] = Form(None),
    declaration_accepted: Optional[bool] = Form(None),
    status: Optional[str] = Form(None),
    created_by: Optional[int] = Form(None),

    documents: List[UploadFile] = File(None),
    db: Session = Depends(get_db)
):
    payload = FurnitureRMReimbursementCreate(
        ra_claim_id=ra_claim_id,
        furniture_name=furniture_name,
        claim_month_year=claim_month_year,
        total_cost_under_policy=total_cost_under_policy,
        expenditure_claimed=expenditure_claimed,
        maximum_eligible_amount=maximum_eligible_amount,
        amount_claimed=amount_claimed,
        eligible_amount=eligible_amount,
        remarks=remarks,
        declaration_accepted=declaration_accepted,
        status=status,
        created_by=created_by
    )

    return create_furniture_rm_reimbursement(
        db=db,
        payload=payload,
        documents=documents
    )


# ---------- PUT ----------
@router.put("/{reimbursement_id}", response_model=FurnitureRMReimbursementResponse)
def update_reimbursement(
    reimbursement_id: int,

    furniture_name: Optional[str] = Form(None),
    claim_month_year: Optional[str] = Form(None),

    total_cost_under_policy: Optional[float] = Form(None),
    expenditure_claimed: Optional[float] = Form(None),
    maximum_eligible_amount: Optional[float] = Form(None),
    amount_claimed: Optional[float] = Form(None),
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
    payload = FurnitureRMReimbursementUpdate(
        furniture_name=furniture_name,
        claim_month_year=claim_month_year,
        total_cost_under_policy=total_cost_under_policy,
        expenditure_claimed=expenditure_claimed,
        maximum_eligible_amount=maximum_eligible_amount,
        amount_claimed=amount_claimed,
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

    record = update_furniture_rm_reimbursement(
        db=db,
        reimbursement_id=reimbursement_id,
        payload=payload,
        documents=documents
    )

    if not record:
        raise HTTPException(
            status_code=404,
            detail="Furniture RM Reimbursement not found"
        )

    return record
