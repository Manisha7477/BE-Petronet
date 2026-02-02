from fastapi import APIRouter, Depends, UploadFile, File, Form
from sqlalchemy.orm import Session
from sqlalchemy.sql import text
import os, uuid

from app.database import get_db
from app.schemas.permit_management.wah_electrical_isolation_schema import (
    WorkAtHeightElectricalIsolationCreate,
    WorkAtHeightElectricalIsolationUpdate
)
from app.crud.permit_management.wah_electrical_isolation_crud import (
    create_wah_electrical_isolation,
    update_wah_electrical_isolation
)

router = APIRouter(
    prefix="/work-at-height/electrical-isolation",
    tags=["WAH Electrical Isolation Permit"]
)

UPLOAD_DIR = "files/wah/electrical_isolation"


# ============================================
# HELPER — Save issuer signature
# ============================================
def _save_issuer_signature(
    file: UploadFile,
    whpis_id: int
) -> str:
    os.makedirs(UPLOAD_DIR, exist_ok=True)
    ext = os.path.splitext(file.filename)[1]
    fname = f"whpis_{whpis_id}_{uuid.uuid4().hex}{ext}"
    path = os.path.join(UPLOAD_DIR, fname)

    with open(path, "wb") as f:
        f.write(file.file.read())

    return f"/files/wah/electrical_isolation/{fname}"


# ============================================
# POST — CREATE + SIGNATURE
# ============================================
@router.post("/", summary="Create WAH Electrical Isolation Permit")
def create_wah_electrical_isolation_api(
    whp_id: int = Form(...),
    work_permit_number: str = Form(None),
    work_clearance_time: str = Form(None),
    work_clearance_date: str = Form(None),
    cross_reference_of_other_permit: str = Form(None),
    department_section_area: str = Form(None),
    equipment_number_to_be_isolated: str = Form(None),
    name_of_equipment_circuit: str = Form(None),
    description_of_work: str = Form(None),
    issuer_name: str = Form(None),
    issuer_designation: str = Form(None),
    created_by: str = Form(None),

    issuer_signature_file: UploadFile = File(None),

    db: Session = Depends(get_db)
):
    payload = {
        "whp_id": whp_id,
        "work_permit_number": work_permit_number,
        "work_clearance_time": work_clearance_time,
        "work_clearance_date": work_clearance_date,
        "cross_reference_of_other_permit": cross_reference_of_other_permit,
        "department_section_area": department_section_area,
        "equipment_number_to_be_isolated": equipment_number_to_be_isolated,
        "name_of_equipment_circuit": name_of_equipment_circuit,
        "description_of_work": description_of_work,
        "issuer_name": issuer_name,
        "issuer_designation": issuer_designation,
        "issuer_signature": None,
        "created_by": created_by,
    }

    obj = WorkAtHeightElectricalIsolationCreate(**payload)
    result = create_wah_electrical_isolation(db, obj)
    whpis_id = result["whpis_id"]

    updates = {}

    if issuer_signature_file:
        updates["issuer_signature"] = _save_issuer_signature(
            issuer_signature_file,
            whpis_id
        )

        sql = text("""
            UPDATE work_at_height_electrical_isolation_permit
            SET issuer_signature = :path,
                updated_at = NOW()
            WHERE whpis_id = :whpis_id
        """)
        db.execute(sql, {
            "path": updates["issuer_signature"],
            "whpis_id": whpis_id
        })
        db.commit()

    return {
        "message": "WAH Electrical Isolation Permit created",
        "whpis_id": whpis_id,
        **updates
    }


# ============================================
# PUT — UPDATE + SIGNATURE
# ============================================
@router.put("/{whpis_id}", summary="Update WAH Electrical Isolation Permit")
def update_wah_electrical_isolation_api(
    whpis_id: int,

    work_permit_number: str = Form(None),
    work_clearance_time: str = Form(None),
    work_clearance_date: str = Form(None),
    cross_reference_of_other_permit: str = Form(None),
    department_section_area: str = Form(None),
    equipment_number_to_be_isolated: str = Form(None),
    name_of_equipment_circuit: str = Form(None),
    description_of_work: str = Form(None),
    issuer_name: str = Form(None),
    issuer_designation: str = Form(None),
    created_by: str = Form(None),

    issuer_signature_file: UploadFile = File(None),

    db: Session = Depends(get_db)
):
    payload = {}

    for k, v in {
        "work_permit_number": work_permit_number,
        "work_clearance_time": work_clearance_time,
        "work_clearance_date": work_clearance_date,
        "cross_reference_of_other_permit": cross_reference_of_other_permit,
        "department_section_area": department_section_area,
        "equipment_number_to_be_isolated": equipment_number_to_be_isolated,
        "name_of_equipment_circuit": name_of_equipment_circuit,
        "description_of_work": description_of_work,
        "issuer_name": issuer_name,
        "issuer_designation": issuer_designation,
        "created_by": created_by,
    }.items():
        if v is not None:
            payload[k] = v

    if payload:
        obj = WorkAtHeightElectricalIsolationUpdate(**payload)
        update_wah_electrical_isolation(db, whpis_id, obj)

    updates = {}

    # Update signature ONLY if new file uploaded
    if issuer_signature_file:
        updates["issuer_signature"] = _save_issuer_signature(
            issuer_signature_file,
            whpis_id
        )

        sql = text("""
            UPDATE work_at_height_electrical_isolation_permit
            SET issuer_signature = :path,
                updated_at = NOW()
            WHERE whpis_id = :whpis_id
        """)
        db.execute(sql, {
            "path": updates["issuer_signature"],
            "whpis_id": whpis_id
        })
        db.commit()

    return {
        "message": "WAH Electrical Isolation Permit updated",
        "whpis_id": whpis_id,
        **updates
    }
