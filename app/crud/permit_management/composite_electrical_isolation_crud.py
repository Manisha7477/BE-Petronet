from sqlalchemy.orm import Session
from sqlalchemy.sql import text

from app.schemas.permit_management.composite_electrical_isolation_schema import (
    CompositeElectricalIsolationPermitCreate,
    CompositeElectricalIsolationPermitUpdate
)

# =================================================
# INSERT HISTORY SNAPSHOT
# =================================================
def insert_composite_electrical_isolation_history(db: Session, ceip_id: int):
    history_sql = text("""
        INSERT INTO composite_electrical_isolation_permit_history (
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
        )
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
            NOW()
        FROM composite_electrical_isolation_permit
        WHERE ceip_id = :ceip_id
    """)

    db.execute(history_sql, {"ceip_id": ceip_id})


# =================================================
# CREATE (MAIN + HISTORY)
# =================================================
def create_electrical_isolation(
    db: Session,
    data: CompositeElectricalIsolationPermitCreate
):
    payload = data.model_dump()

    insert_sql = text("""
        INSERT INTO composite_electrical_isolation_permit (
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
            created_by
        )
        VALUES (
            :composite_work_permit_id,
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
            :status,
            :created_by
        )
        RETURNING ceip_id
    """)

    result = db.execute(insert_sql, payload)
    ceip_id = result.scalar()

    # ✅ AUTO INSERT HISTORY
    insert_composite_electrical_isolation_history(db, ceip_id)

    db.commit()

    return {"ceip_id": ceip_id}


# =================================================
# UPDATE (MAIN + HISTORY)
# =================================================
def update_electrical_isolation(
    db: Session,
    ceip_id: int,
    data: CompositeElectricalIsolationPermitUpdate
):
    payload = data.model_dump(exclude_unset=True)

    if not payload:
        return False

    set_clause = ", ".join([f"{k} = :{k}" for k in payload.keys()])

    update_sql = text(f"""
        UPDATE composite_electrical_isolation_permit
        SET {set_clause},
            updated_at = NOW()
        WHERE ceip_id = :ceip_id
    """)

    payload["ceip_id"] = ceip_id
    db.execute(update_sql, payload)

    # ✅ AUTO INSERT HISTORY ON UPDATE
    insert_composite_electrical_isolation_history(db, ceip_id)

    db.commit()

    return True
