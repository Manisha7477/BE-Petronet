from sqlalchemy.orm import Session
from sqlalchemy.sql import text


def get_all_composite_electrical_isolation_permits(db: Session):
    query = text("""
        SELECT
            ceip_id,
            composite_work_permit_id,
            work_permit_number,
            work_clearance_time,
            work_clearance_date,
            cross_reference_of_other_permit,
            department_section_area,
            equipment_number_to_be_isolated,
            name_of_equipment_circuit,
            description_of_work,
            issuer_name,
            issuer_designation,
            issuer_signature,
            status,
            created_by,
            created_at,
            updated_at
        FROM composite_electrical_isolation_permit
        ORDER BY ceip_id DESC
    """)

    result = db.execute(query).mappings().all()
    return result


def get_composite_electrical_isolation_permit_by_id(
    db: Session,
    ceip_id: int
):
    query = text("""
        SELECT
            ceip_id,
            composite_work_permit_id,
            work_permit_number,
            work_clearance_time,
            work_clearance_date,
            cross_reference_of_other_permit,
            department_section_area,
            equipment_number_to_be_isolated,
            name_of_equipment_circuit,
            description_of_work,
            issuer_name,
            issuer_designation,
            issuer_signature,
            status,
            created_by,
            created_at,
            updated_at
        FROM composite_electrical_isolation_permit
        WHERE ceip_id = :ceip_id
    """)

    result = db.execute(
        query,
        {"ceip_id": ceip_id}
    ).mappings().first()

    return result
