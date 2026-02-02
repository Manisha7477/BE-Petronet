from datetime import date
from fastapi import APIRouter, Body, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import text


from typing import List, Optional
from fastapi import Query


from fastapi import UploadFile, File, Form
import os
import shutil
from fastapi import status

# from app.crud.claim.out_of_packet_crud_ import create_admission_child, create_allowance_claim, create_out_of_pocket_entry, get_employee_children_by_user_id, update_admission_child, update_allowance_claim, update_out_of_pocket_entry
from app.crud.claim.out_of_packet_crud_ import create_admission_child, create_allowance_claim, get_employee_children_by_user_id, insert_allowance_claim_history, update_admission_child, update_allowance_claim
from app.database import get_db
from app.models.claim.allowance_claim import AllowanceClaim
from app.schemas.claim.allowance_claim_schema import AllowanceAdmissionChildCreate, AllowanceAdmissionChildUpdate, AllowanceClaimCreate,AllowanceClaimUpdate, EmployeeChildDropdown




UPLOAD_BASE = "files"

def save_file(upload: UploadFile, folder: str) -> str:
    os.makedirs(f"{UPLOAD_BASE}/{folder}", exist_ok=True)
    file_path = f"{UPLOAD_BASE}/{folder}/{upload.filename}"

    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(upload.file, buffer)

    return file_path





router = APIRouter(
    prefix="/api/allowance",
    tags=["allowance Claim Entry"]
)


from datetime import datetime, date

def str_to_date(value: str | None):
    if not value:
        return None
    return datetime.strptime(value, "%Y-%m-%d").date()

def str_to_bool(value):
    if value is None:
        return None
    if isinstance(value, bool):
        return value
    return value.lower() == "true"


@router.post("/claim", status_code=status.HTTP_201_CREATED)
def create_claim(
    # -------- Required --------
    ra_claim_id: int = Form(...),

    # -------- Employee Info --------
    employee_name: str | None = Form(None),
    employee_id: str | None = Form(None),
    department: str | None = Form(None),
    designation: str | None = Form(None),
    station: str | None = Form(None),
    grade: str | None = Form(None),
    from_location: str | None = Form(None),
    to_location: str | None = Form(None),
    effective_transfer_date: str | None = Form(None),
    claim_date: str | None = Form(None),

    # -------- Travel --------
    travel_from: str | None = Form(None),
    travel_to: str | None = Form(None),
    travel_mode: str | None = Form(None),
    travel_date: str | None = Form(None),
    number_of_passengers: int | None = Form(None),
    travel_amount: float | None = Form(None),
    travel_remarks: str | None = Form(None),
    include_travel: bool | None = Form(None),
    travel_documents: UploadFile | None = File(None),

    # -------- Displacement --------
    displacement_city: str | None = Form(None),
    no_of_days_claimed: int | None = Form(None),
    displacement_rate: float | None = Form(None),
    displacement_amount: float | None = Form(None),
    maximum_eligible_days: int | None = Form(None),
    displacement_remarks: str | None = Form(None),
    include_displacement: bool | None = Form(None),
    displacement_documents: UploadFile | None = File(None),

    # -------- Settling --------
    basic_pay_monthly: float | None = Form(None),
    dearness_allowance_monthly: float | None = Form(None),
    eligible_settling_amount: float | None = Form(None),
    settling_remarks: str | None = Form(None),
    include_settling: bool | None = Form(None),
    settling_documents: UploadFile | None = File(None),

    # -------- Goods Transport --------
    transport_mode: str | None = Form(None),
    transport_distance_km: float | None = Form(None),
    freight_amount: float | None = Form(None),
    goods_transport_remarks: str | None = Form(None),
    amount_claimed_household_transport: float | None = Form(None),
    include_goods_transport: bool | None = Form(None),
    goods_transport_documents: UploadFile | None = File(None),

    # -------- Packaging --------
    amount_claimed_packaging: float | None = Form(None),
    packaging_vendor: str | None = Form(None),
    packaging_bill_no: str | None = Form(None),
    packaging_remarks: str | None = Form(None),
    maximum_eligible_amount_packaging: float | None = Form(None),
    include_packaging: bool | None = Form(None),
    packaging_documents: UploadFile | None = File(None),

    # -------- Insurance --------
    insurance_company: str | None = Form(None),
    policy_no: str | None = Form(None),
    insurance_amount: float | None = Form(None),
    insurance_start_date: str | None = Form(None),
    insurance_end_date: str | None = Form(None),
    insurance_remarks: str | None = Form(None),
    include_insurance: bool | None = Form(None),
    insurance_documents: UploadFile | None = File(None),

    # -------- Vehicle Transport --------
    vehicle_type: str | None = Form(None),
    vehicle_registration_no: str | None = Form(None),
    vehicle_transport_mode: str | None = Form(None),
    vehicle_transport_amount: float | None = Form(None),
    vehicle_transport_distance_km: float | None = Form(None),
    vehicle_transport_remarks: str | None = Form(None),
    include_vehicle_transport: bool | None = Form(None),
    vehicle_transport_documents: UploadFile | None = File(None),

    # -------- Totals --------
    total_travel: float | None = Form(None),
    total_displacement: float | None = Form(None),
    total_settling: float | None = Form(None),
    total_goods_transport: float | None = Form(None),
    total_packaging: float | None = Form(None),
    total_insurance: float | None = Form(None),
    total_vehicle_transport: float | None = Form(None),
    total_admission: float | None = Form(None),
    grand_total: float | None = Form(None),

    remarks: str | None = Form(None),
    status: str | None = Form(None),

    # -------- Audit --------
    created_by: int | None = Form(None),
    updated_by: int | None = Form(None),

    db: Session = Depends(get_db)
):
    payload = locals().copy()
    payload.pop("db")

    # -------- File handling --------
    file_fields = {
        "travel_documents": ("travel", travel_documents),
        "displacement_documents": ("displacement", displacement_documents),
        "settling_documents": ("settling", settling_documents),
        "goods_transport_documents": ("goods", goods_transport_documents),
        "packaging_documents": ("packaging", packaging_documents),
        "insurance_documents": ("insurance", insurance_documents),
        "vehicle_transport_documents": ("vehicle", vehicle_transport_documents),
    }

    for field, (folder, file) in file_fields.items():
        if file:
            payload[field] = save_file(file, folder)

    data = AllowanceClaimCreate(**payload)
    claim_id = create_allowance_claim(db, data)

    return {
        "message": "Allowance claim created successfully",
        "allowance_claim_id": claim_id
    }


from datetime import datetime, date
from fastapi import Form, Depends, HTTPException
from sqlalchemy.orm import Session

def to_date(val):
    if not val:
        return None
    if isinstance(val, date):
        return val
    return datetime.strptime(val, "%Y-%m-%d").date()


@router.put("/claim/{claim_id}")
def update_claim_approval_fields(
    claim_id: int,
    payload: dict = Body(...),
    db: Session = Depends(get_db)
):
    claim = db.query(AllowanceClaim).filter(
        AllowanceClaim.allowance_claim_id == claim_id
    ).first()

    if not claim:
        raise HTTPException(404, "Claim not found")

    allowed_fields = {
        "updated_by_supervisor",
        "updated_by_supervisor_name",
        "supervisor_comment",
        "updated_by_hr",
        "updated_by_hr_name",
        "hr_comment",
        "updated_by_finance",
        "updated_by_finance_name",
        "finance_comment",
        "status",          # ← optional (since you are sending it)
        "updated_by"       # ← optional
    }

    update_data = {}

    for key, value in payload.items():
        if key in allowed_fields and value is not None:
            if "updated_by_" in key and "name" not in key:
                update_data[key] = to_date(value)
            else:
                update_data[key] = value

    if not update_data:
        raise HTTPException(
            status_code=400,
            detail="No approval fields provided to update"
        )

    for key, value in update_data.items():
        setattr(claim, key, value)

    db.commit()
    db.refresh(claim)

    return {
        "message": "Approval fields updated successfully",
        "updated_fields": list(update_data.keys()),
        "allowance_claim_id": claim_id
    }























from fastapi import Form, File, UploadFile
from typing import Optional, List
import os, uuid

UPLOAD_DIR = "files/admission_child_docs"
os.makedirs(UPLOAD_DIR, exist_ok=True)

@router.post("/admission-child")
async def create_child(
    allowance_claim_id: int = Form(...),

    child_name: Optional[str] = Form(None),
    relationship: Optional[str] = Form(None),
    class_studying: Optional[str] = Form(None),
    school_name: Optional[str] = Form(None),
    amount_claimed: Optional[float] = Form(None),
    remarks: Optional[str] = Form(None),
    
    user_id: Optional[int] = Form(None),
    station_id: Optional[int] = Form(None),

    documents: Optional[List[UploadFile]] = File(None),
    db: Session = Depends(get_db)
):
    saved_files = []

    if documents:
        for doc in documents:
            ext = os.path.splitext(doc.filename)[1]
            filename = f"{uuid.uuid4()}{ext}"

            # ✅ FULL RELATIVE PATH
            relative_path = os.path.join(UPLOAD_DIR, filename)

            with open(relative_path, "wb") as f:
                f.write(await doc.read())

            saved_files.append(relative_path)

    # ✅ store full paths in DB
    document_names = ",".join(saved_files) if saved_files else None

    payload = AllowanceAdmissionChildCreate(
        allowance_claim_id=allowance_claim_id,
        child_name=child_name,
        relationship=relationship,
        class_studying=class_studying,
        school_name=school_name,
        amount_claimed=amount_claimed,
        remarks=remarks,
        document_names=document_names,
        user_id=user_id,
        station_id=station_id
    )

    child_id = create_admission_child(db, payload)

    result = db.execute(
        text("""
            SELECT *
            FROM allowance_admission_child
            WHERE allowance_admission_child_id = :id
        """),
        {"id": child_id}
    ).mappings().first()

    return {
        "message": "Admission child created successfully",
        "data": result,
        "documents": saved_files
    }



@router.put("/admission-child/{child_id}")
async def update_child(
    child_id: int,

    child_name: Optional[str] = Form(None),
    relationship: Optional[str] = Form(None),
    class_studying: Optional[str] = Form(None),
    school_name: Optional[str] = Form(None),
    amount_claimed: Optional[float] = Form(None),
    remarks: Optional[str] = Form(None),
    updated_by: Optional[int] = Form(None),
    user_id: Optional[int] = Form(None),
    station_id: Optional[int] = Form(None),
    documents: Optional[List[UploadFile]] = File(None),
    db: Session = Depends(get_db)
):
    saved_files = []

    if documents:
        for doc in documents:
            ext = os.path.splitext(doc.filename)[1]
            filename = f"{uuid.uuid4()}{ext}"

            # ✅ FULL RELATIVE PATH
            relative_path = os.path.join(UPLOAD_DIR, filename)

            with open(relative_path, "wb") as f:
                f.write(await doc.read())

            saved_files.append(relative_path)

    document_names = ",".join(saved_files) if saved_files else None

    payload = AllowanceAdmissionChildUpdate(
        child_name=child_name,
        relationship=relationship,
        class_studying=class_studying,
        school_name=school_name,
        amount_claimed=amount_claimed,
        remarks=remarks,
        document_names=document_names,
        updated_by=updated_by,
        user_id=user_id,
        station_id=station_id
    )

    updated = update_admission_child(db, child_id, payload)
    if not updated:
        raise HTTPException(status_code=404, detail="Admission child not found")

    result = db.execute(
        text("""
            SELECT *
            FROM allowance_admission_child
            WHERE allowance_admission_child_id = :id
        """),
        {"id": child_id}
    ).mappings().first()

    return {
        "message": "Admission child updated successfully",
        "data": result,
        "documents": saved_files
    }
