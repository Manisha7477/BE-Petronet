from sqlalchemy.orm import Session
from sqlalchemy.sql import text


def get_all_work_at_height_electrical_isolation_permits(db: Session):
    query = text("""
        SELECT
            whpis_id,
            whp_id,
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
            created_by,
            created_at,
            updated_at
        FROM work_at_height_electrical_isolation_permit
        ORDER BY whpis_id DESC
    """)

    return db.execute(query).mappings().all()


def get_work_at_height_electrical_isolation_permit_by_id(
    db: Session,
    whpis_id: int
):
    query = text("""
        SELECT
            whpis_id,
            whp_id,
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
            created_by,
            created_at,
            updated_at
        FROM work_at_height_electrical_isolation_permit
        WHERE whpis_id = :whpis_id
    """)

    return db.execute(
        query,
        {"whpis_id": whpis_id}
    ).mappings().first()
