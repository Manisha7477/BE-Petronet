from sqlalchemy.orm import Session
from sqlalchemy.sql import text

from app.schemas.permit_management.wah_electrical_energization_schema import (
    WorkAtHeightElectricalEnergizationCreate,
    WorkAtHeightElectricalEnergizationUpdate,
)

# =================================================
# INSERT HISTORY SNAPSHOT
# =================================================
def insert_wah_electrical_energization_history(db: Session, whpep_id: int):
    history_sql = text("""
        INSERT INTO work_at_height_electrical_energization_permit_history (
            whpep_id,
            whp_id,
            work_permit_number,
            work_clearance_time,
            work_clearance_date,
            name_of_equipment_circuit,
            department_section_area,
            equipment_number_to_be_energized,
            cross_reference_of_other_permit,
            issuer_name,
            issuer_designation,
            issuer_signature,
            created_by,
            created_at,
            updated_at
        )
        SELECT
            whpep_id,
            whp_id,
            work_permit_number,
            work_clearance_time,
            work_clearance_date,
            name_of_equipment_circuit,
            department_section_area,
            equipment_number_to_be_energized,
            cross_reference_of_other_permit,
            issuer_name,
            issuer_designation,
            issuer_signature,
            created_by,
            created_at,
            NOW()
        FROM work_at_height_electrical_energization_permit
        WHERE whpep_id = :whpep_id
    """)

    db.execute(history_sql, {"whpep_id": whpep_id})


# =================================================
# CREATE (MAIN + HISTORY)
# =================================================
def create_wah_electrical_energization(
    db: Session,
    data: WorkAtHeightElectricalEnergizationCreate
):
    payload = data.model_dump()

    insert_sql = text("""
        INSERT INTO work_at_height_electrical_energization_permit (
            whp_id,
            work_permit_number,
            work_clearance_time,
            work_clearance_date,
            name_of_equipment_circuit,
            department_section_area,
            equipment_number_to_be_energized,
            cross_reference_of_other_permit,
            issuer_name,
            issuer_designation,
            issuer_signature,
            created_by
        )
        VALUES (
            :whp_id,
            :work_permit_number,
            :work_clearance_time,
            :work_clearance_date,
            :name_of_equipment_circuit,
            :department_section_area,
            :equipment_number_to_be_energized,
            :cross_reference_of_other_permit,
            :issuer_name,
            :issuer_designation,
            :issuer_signature,
            :created_by
        )
        RETURNING whpep_id
    """)

    result = db.execute(insert_sql, payload)
    whpep_id = result.scalar()

    # ✅ AUTO INSERT HISTORY
    insert_wah_electrical_energization_history(db, whpep_id)

    db.commit()

    return {"whpep_id": whpep_id}


# =================================================
# UPDATE (MAIN + HISTORY)
# =================================================
def update_wah_electrical_energization(
    db: Session,
    whpep_id: int,
    data: WorkAtHeightElectricalEnergizationUpdate
):
    payload = data.model_dump(exclude_unset=True)

    if not payload:
        return False

    set_clause = ", ".join([f"{k} = :{k}" for k in payload.keys()])

    update_sql = text(f"""
        UPDATE work_at_height_electrical_energization_permit
        SET {set_clause},
            updated_at = NOW()
        WHERE whpep_id = :whpep_id
    """)

    payload["whpep_id"] = whpep_id
    db.execute(update_sql, payload)

    # ✅ AUTO INSERT HISTORY ON UPDATE
    insert_wah_electrical_energization_history(db, whpep_id)

    db.commit()

    return True
