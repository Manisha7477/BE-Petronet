from sqlalchemy.orm import Session
from sqlalchemy.sql import text


def get_all_composite_electrical_energization_permits(db: Session):
    query = text("""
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
            updated_at
        FROM composite_electrical_energization_permit
        ORDER BY ceep_id DESC
    """)

    result = db.execute(query).mappings().all()
    return result


def get_composite_electrical_energization_permit_by_id(
    db: Session,
    ceep_id: int
):
    query = text("""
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
            updated_at
        FROM composite_electrical_energization_permit
        WHERE ceep_id = :ceep_id
    """)

    result = db.execute(
        query,
        {"ceep_id": ceep_id}
    ).mappings().first()

    return result
