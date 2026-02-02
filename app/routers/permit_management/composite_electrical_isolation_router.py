from fastapi import APIRouter, Depends, UploadFile, File, Form
from sqlalchemy.orm import Session
from sqlalchemy.sql import text
import os, uuid

from app.database import get_db
from app.schemas.permit_management.composite_electrical_isolation_schema import (
    CompositeElectricalIsolationPermitCreate,
    CompositeElectricalIsolationPermitUpdate
)
from app.crud.permit_management.composite_electrical_isolation_crud import (
    create_electrical_isolation,
    update_electrical_isolation
)

router = APIRouter(
    prefix="/composite-electrical-isolation",
    tags=["Composite Electrical Isolation Permit"]
)

UPLOAD_DIR = "files/cwp/electrical_isolation"


# =================================================
# HELPER — SAVE SIGNATURE
# =================================================
def _save_issuer_signature(file: UploadFile, ceip_id: int) -> str:
    os.makedirs(UPLOAD_DIR, exist_ok=True)
    ext = os.path.splitext(file.filename)[1]
    fname = f"ceip_{ceip_id}_{uuid.uuid4().hex}{ext}"
    path = os.path.join(UPLOAD_DIR, fname)

    with open(path, "wb") as f:
        f.write(file.file.read())

    return f"/files/cwp/electrical_isolation/{fname}"


# =================================================
# POST — CREATE + SIGNATURE
# =================================================
@router.post("/", summary="Create Electrical Isolation Permit")
def create_ceip(
    composite_work_permit_id: int = Form(...),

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
    status: str = Form(None),
    created_by: str = Form(None),

    issuer_signature_file: UploadFile = File(None),

    db: Session = Depends(get_db)
):
    payload = CompositeElectricalIsolationPermitCreate(
        composite_work_permit_id=composite_work_permit_id,
        work_permit_number=work_permit_number,
        work_clearance_time=work_clearance_time,
        work_clearance_date=work_clearance_date,
        cross_reference_of_other_permit=cross_reference_of_other_permit,
        department_section_area=department_section_area,
        equipment_number_to_be_isolated=equipment_number_to_be_isolated,
        name_of_equipment_circuit=name_of_equipment_circuit,
        description_of_work=description_of_work,
        issuer_name=issuer_name,
        issuer_designation=issuer_designation,
        status=status,
        created_by=created_by,
    )

    result = create_electrical_isolation(db, payload)
    ceip_id = result["ceip_id"]

    updates = {}

    if issuer_signature_file:
        updates["issuer_signature"] = _save_issuer_signature(
            issuer_signature_file, ceip_id
        )

        sql = text("""
            UPDATE composite_electrical_isolation_permit
            SET issuer_signature = :issuer_signature
            WHERE ceip_id = :ceip_id
        """)

        db.execute(sql, {
            "issuer_signature": updates["issuer_signature"],
            "ceip_id": ceip_id
        })
        db.commit()

    return {
        "message": "Electrical Isolation Permit created",
        "ceip_id": ceip_id,
        **updates
    }


# =================================================
# PUT — UPDATE + SIGNATURE
# =================================================
@router.put("/{ceip_id}", summary="Update Electrical Isolation Permit")
def update_ceip(
    ceip_id: int,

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
    status: str = Form(None),

    issuer_signature_file: UploadFile = File(None),

    db: Session = Depends(get_db)
):
    payload = CompositeElectricalIsolationPermitUpdate(
        work_permit_number=work_permit_number,
        work_clearance_time=work_clearance_time,
        work_clearance_date=work_clearance_date,
        cross_reference_of_other_permit=cross_reference_of_other_permit,
        department_section_area=department_section_area,
        equipment_number_to_be_isolated=equipment_number_to_be_isolated,
        name_of_equipment_circuit=name_of_equipment_circuit,
        description_of_work=description_of_work,
        issuer_name=issuer_name,
        issuer_designation=issuer_designation,
        status=status,
    )

    update_electrical_isolation(db, ceip_id, payload)

    updates = {}

    # Update signature ONLY if new file uploaded
    if issuer_signature_file:
        updates["issuer_signature"] = _save_issuer_signature(
            issuer_signature_file, ceip_id
        )

        sql = text("""
            UPDATE composite_electrical_isolation_permit
            SET issuer_signature = :issuer_signature
            WHERE ceip_id = :ceip_id
        """)

        db.execute(sql, {
            "issuer_signature": updates["issuer_signature"],
            "ceip_id": ceip_id
        })
        db.commit()

    return {
        "message": "Electrical Isolation Permit updated",
        "ceip_id": ceip_id,
        **updates
    }
