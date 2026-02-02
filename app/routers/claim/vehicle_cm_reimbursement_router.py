from datetime import date
from typing import List, Optional

from fastapi import (
    APIRouter, Depends, HTTPException,
    UploadFile, File, Form
)
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.claim.vehicle_cm_reimbursement_schema import (
    VehicleCMReimbursementCreate,
    VehicleCMReimbursementUpdate,
    VehicleCMReimbursementResponse
)
from app.crud.claim.vehicle_cm_reimbursement_crud import (
    create_vehicle_cm_reimbursement,
    update_vehicle_cm_reimbursement
)

router = APIRouter(
    prefix="/api/vehicle-cm-reimbursement",
    tags=["Vehicle CM Reimbursement"]
)


# ---------- POST ----------
@router.post("/", response_model=VehicleCMReimbursementResponse)
def create_reimbursement(
    ra_claim_id: int = Form(...),

    vehicle_name: Optional[str] = Form(None),
    claim_month_year: Optional[str] = Form(None),

    vehicle_no: Optional[str] = Form(None),
    vehicle_type: Optional[str] = Form(None),
    fuel_type: Optional[str] = Form(None),

    rc_expiry_date: Optional[date] = Form(None),
    insurance_expiry_date: Optional[date] = Form(None),

    fuel_claim_amount: Optional[float] = Form(None),
    applicable_fuel_rate: Optional[float] = Form(None),
    fuel_claimed_liters: Optional[float] = Form(None),

    maintenance_claim_amount: Optional[float] = Form(None),
    fixed_conveyance_claim: Optional[bool] = Form(None),
    fixed_conveyance_claim_amount: Optional[float] = Form(None),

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
    remarks: Optional[str] = Form(None),
    declaration_accepted: Optional[bool] = Form(None),
    status: Optional[str] = Form(None),
    created_by: Optional[int] = Form(None),

    documents: List[UploadFile] = File(None),
    db: Session = Depends(get_db)
):
    payload = VehicleCMReimbursementCreate(
        ra_claim_id=ra_claim_id,
        vehicle_name=vehicle_name,
        claim_month_year=claim_month_year,
        vehicle_no=vehicle_no,
        vehicle_type=vehicle_type,
        fuel_type=fuel_type,
        rc_expiry_date=rc_expiry_date,
        insurance_expiry_date=insurance_expiry_date,
        fuel_claim_amount=fuel_claim_amount,
        applicable_fuel_rate=applicable_fuel_rate,
        fuel_claimed_liters=fuel_claimed_liters,
        maintenance_claim_amount=maintenance_claim_amount,
        fixed_conveyance_claim=fixed_conveyance_claim,
        fixed_conveyance_claim_amount=fixed_conveyance_claim_amount,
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
        created_by=created_by
    )

    return create_vehicle_cm_reimbursement(
        db=db,
        payload=payload,
        documents=documents
    )


# ---------- PUT ----------
@router.put("/{reimbursement_id}", response_model=VehicleCMReimbursementResponse)
def update_reimbursement(
    reimbursement_id: int,

    vehicle_name: Optional[str] = Form(None),
    claim_month_year: Optional[str] = Form(None),

    vehicle_no: Optional[str] = Form(None),
    vehicle_type: Optional[str] = Form(None),
    fuel_type: Optional[str] = Form(None),

    rc_expiry_date: Optional[date] = Form(None),
    insurance_expiry_date: Optional[date] = Form(None),

    fuel_claim_amount: Optional[float] = Form(None),
    applicable_fuel_rate: Optional[float] = Form(None),
    fuel_claimed_liters: Optional[float] = Form(None),

    maintenance_claim_amount: Optional[float] = Form(None),
    fixed_conveyance_claim: Optional[bool] = Form(None),
    fixed_conveyance_claim_amount: Optional[float] = Form(None),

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
    payload = VehicleCMReimbursementUpdate(
        vehicle_name=vehicle_name,
        claim_month_year=claim_month_year,
        vehicle_no=vehicle_no,
        vehicle_type=vehicle_type,
        fuel_type=fuel_type,
        rc_expiry_date=rc_expiry_date,
        insurance_expiry_date=insurance_expiry_date,
        fuel_claim_amount=fuel_claim_amount,
        applicable_fuel_rate=applicable_fuel_rate,
        fuel_claimed_liters=fuel_claimed_liters,
        maintenance_claim_amount=maintenance_claim_amount,
        fixed_conveyance_claim=fixed_conveyance_claim,
        fixed_conveyance_claim_amount=fixed_conveyance_claim_amount,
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
    print("payload",payload)

    record = update_vehicle_cm_reimbursement(
        db=db,
        reimbursement_id=reimbursement_id,
        payload=payload,
        documents=documents
    )

    if not record:
        raise HTTPException(
            status_code=404,
            detail="Vehicle CM Reimbursement not found"
        )

    return record
