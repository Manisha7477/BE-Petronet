from sqlalchemy.orm import Session
from sqlalchemy.sql import text

from app.schemas.permit_management.composite_electrical_energization_schema import (
    CompositeElectricalEnergizationPermitCreate,
    CompositeElectricalEnergizationPermitUpdate
)

# =================================================
# INSERT HISTORY SNAPSHOT
# =================================================
def insert_composite_electrical_energization_history(db: Session, ceep_id: int):
    history_sql = text("""
        INSERT INTO composite_electrical_energization_permit_history (
            ceep_id,
            composite_work_permit_id,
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
            status,
            created_by,
            created_at,
            updated_at
        )
        SELECT
            ceep_id,
            composite_work_permit_id,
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
            status,
            created_by,
            created_at,
            NOW()
        FROM composite_electrical_energization_permit
        WHERE ceep_id = :ceep_id
    """)

    db.execute(history_sql, {"ceep_id": ceep_id})


# =================================================
# CREATE (MAIN + HISTORY)
# =================================================
def create_electrical_energization(
    db: Session,
    data: CompositeElectricalEnergizationPermitCreate
):
    payload = data.model_dump()

    insert_sql = text("""
        INSERT INTO composite_electrical_energization_permit (
            composite_work_permit_id,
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
            status,
            created_by
        )
        VALUES (
            :composite_work_permit_id,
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
            :status,
            :created_by
        )
        RETURNING ceep_id
    """)

    result = db.execute(insert_sql, payload)
    ceep_id = result.scalar()

    # ✅ AUTO INSERT HISTORY
    insert_composite_electrical_energization_history(db, ceep_id)

    db.commit()

    return {"ceep_id": ceep_id}


# =================================================
# UPDATE (MAIN + HISTORY)
# =================================================
def update_electrical_energization(
    db: Session,
    ceep_id: int,
    data: CompositeElectricalEnergizationPermitUpdate
):
    payload = data.model_dump(exclude_unset=True)

    if not payload:
        return False

    set_clause = ", ".join([f"{k} = :{k}" for k in payload.keys()])

    update_sql = text(f"""
        UPDATE composite_electrical_energization_permit
        SET {set_clause},
            updated_at = NOW()
        WHERE ceep_id = :ceep_id
    """)

    payload["ceep_id"] = ceep_id
    db.execute(update_sql, payload)

    # ✅ AUTO INSERT HISTORY ON UPDATE
    insert_composite_electrical_energization_history(db, ceep_id)

    db.commit()

    return True
