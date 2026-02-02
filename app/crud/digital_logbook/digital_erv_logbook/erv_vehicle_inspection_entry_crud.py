# app/crud/erv_vehicle_inspection_crud.py
from sqlalchemy.orm import Session
from sqlalchemy import text
from app.schemas.digital_logbook.digital_erv_logbook.erv_vehicle_inspection_entry_schema import (
    ERVVehicleInspectionCreate,
    ERVVehicleInspectionUpdate
)


def create_erv_vehicle_inspection(db: Session, payload: ERVVehicleInspectionCreate):
    query = text("""
        INSERT INTO erv_vehicle_inspection_log (
            category_master_id,
            inspection_date, diesel,
            kilometer_reading, trail_run_kilometer,
            cleaning, head_lamp_condition,
            siren_condition, vvf_set_condition,
            brake_condition, tyre_condition,
            battery_voltage_condition, hydraulic_oil_level,
            hydraulic_tank_line_condition, rto_condition,
            ball_valve_condition, number_of_hose_pipe,
            hose_pipe_condition,
            any_observation, remarks,
            driver_signature, technician_signature   ,created_at,created_by ,updated_at ,updated_by

        )
        VALUES (
            :category_master_id,
            :inspection_date, :diesel,
            :kilometer_reading, :trail_run_kilometer,
            :cleaning, :head_lamp_condition,
            :siren_condition, :vvf_set_condition,
            :brake_condition, :tyre_condition,
            :battery_voltage_condition, :hydraulic_oil_level,
            :hydraulic_tank_line_condition, :rto_condition,
            :ball_valve_condition, :number_of_hose_pipe,
            :hose_pipe_condition,
            :any_observation, :remarks,
            :driver_signature, :technician_signature
                 ,:created_at,:created_by ,:updated_at ,:updated_by

        )
        RETURNING evi_id
    """)

    result = db.execute(query, payload.model_dump())
    db.commit()
    return result.fetchone()[0]


def update_erv_vehicle_inspection(
    db: Session,
    evi_id: int,
    payload: ERVVehicleInspectionUpdate
):
    data = payload.model_dump(exclude_unset=True)

    if not data:
        return False

    set_clause = ", ".join([f"{key} = :{key}" for key in data.keys()])
    data["evi_id"] = evi_id

    query = text(f"""
        UPDATE erv_vehicle_inspection_log
        SET {set_clause}
        WHERE evi_id = :evi_id
    """)

    db.execute(query, data)
    db.commit()
    return True


def delete_erv_vehicle_inspection(db: Session, evi_id: int):
    query = text("""
        DELETE FROM erv_vehicle_inspection_log
        WHERE evi_id = :evi_id
    """)
    result = db.execute(query, {"evi_id": evi_id})
    db.commit()
    return result.rowcount > 0
