from sqlalchemy.orm import Session
from sqlalchemy.sql import text


def get_all_work_at_height_electrical_energization_permits(db: Session):
    query = text("""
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
            updated_at
        FROM work_at_height_electrical_energization_permit
        ORDER BY whpep_id DESC
    """)

    return db.execute(query).mappings().all()


def get_work_at_height_electrical_energization_permit_by_id(
    db: Session,
    whpep_id: int
):
    query = text("""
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
            updated_at
        FROM work_at_height_electrical_energization_permit
        WHERE whpep_id = :whpep_id
    """)

    return db.execute(
        query,
        {"whpep_id": whpep_id}
    ).mappings().first()
