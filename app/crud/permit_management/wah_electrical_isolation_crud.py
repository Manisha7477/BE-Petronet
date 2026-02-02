from sqlalchemy.orm import Session
from sqlalchemy.sql import text

from app.schemas.permit_management.wah_electrical_isolation_schema import (
    WorkAtHeightElectricalIsolationCreate,
    WorkAtHeightElectricalIsolationUpdate
)

# =================================================
# INSERT HISTORY SNAPSHOT (NO whpis_id)
# =================================================
def insert_wah_electrical_isolation_history(db: Session, whpis_id: int):
    history_sql = text("""
        INSERT INTO work_at_height_electrical_isolation_permit_history (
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
        )
        SELECT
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
            NOW()
        FROM work_at_height_electrical_isolation_permit
        WHERE whpis_id = :whpis_id
    """)

    db.execute(history_sql, {"whpis_id": whpis_id})


# =================================================
# CREATE (MAIN + HISTORY)
# =================================================
def create_wah_electrical_isolation(
    db: Session,
    data: WorkAtHeightElectricalIsolationCreate
):
    payload = data.model_dump()

    insert_sql = text("""
        INSERT INTO work_at_height_electrical_isolation_permit (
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
            created_by
        )
        VALUES (
            :whp_id,
            :work_permit_number,
            :work_clearance_time,
            :work_clearance_date,
            :cross_reference_of_other_permit,
            :department_section_area,
            :equipment_number_to_be_isolated,
            :name_of_equipment_circuit,
            :description_of_work,
            :issuer_name,
            :issuer_designation,
            :issuer_signature,
            :created_by
        )
        RETURNING whpis_id
    """)

    result = db.execute(insert_sql, payload)
    whpis_id = result.scalar()

    # ✅ INSERT HISTORY SNAPSHOT
    insert_wah_electrical_isolation_history(db, whpis_id)

    db.commit()

    return {"whpis_id": whpis_id}


# =================================================
# UPDATE (MAIN + HISTORY)
# =================================================
def update_wah_electrical_isolation(
    db: Session,
    whpis_id: int,
    data: WorkAtHeightElectricalIsolationUpdate
):
    payload = data.model_dump(exclude_unset=True)

    if not payload:
        return False

    set_clause = ", ".join([f"{k} = :{k}" for k in payload.keys()])

    update_sql = text(f"""
        UPDATE work_at_height_electrical_isolation_permit
        SET {set_clause},
            updated_at = NOW()
        WHERE whpis_id = :whpis_id
    """)

    payload["whpis_id"] = whpis_id
    db.execute(update_sql, payload)

    # ✅ INSERT HISTORY SNAPSHOT ON UPDATE
    insert_wah_electrical_isolation_history(db, whpis_id)

    db.commit()

    return True
