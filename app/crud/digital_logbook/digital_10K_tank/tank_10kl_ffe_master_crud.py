# app/crud/tank_10kl_ffe_crud.py
from sqlalchemy.orm import Session
from sqlalchemy import text
from app.schemas.digital_logbook.digital_10K_tank.tank_10kl_ffe_master_schema import (
    Tank10KLFfeCreate,
    Tank10KLFfeUpdate
)


def create_tank_10kl_ffe(db: Session, payload: Tank10KLFfeCreate):
    query = text("""
        INSERT INTO tank_10kl_ffe_master (
            station, station_in_charge, shift,
            start_time, entry_date, status,
            sign_shift_a, sign_shift_b, sign_shift_c,created_at,created_by ,updated_at ,updated_by, sign_station_incharge,
            name_shift_a, name_shift_b, name_shift_c, name_station_incharge
        )
        VALUES (
            :station, :station_in_charge, :shift,
            :start_time, :entry_date, :status,
            :sign_shift_a, :sign_shift_b, :sign_shift_c,:created_at,:created_by ,:updated_at ,:updated_by, :sign_station_incharge,
            :name_shift_a, :name_shift_b, :name_shift_c, :name_station_incharge
        )
        RETURNING tank_ffe_id
    """)

    result = db.execute(query, payload.model_dump())
    db.commit()
    return result.fetchone()[0]


def update_tank_10kl_ffe(
    db: Session,
    tank_ffe_id: int,
    data: dict
):
    # remove None values
    data = {k: v for k, v in data.items() if v is not None}

    if not data:
        return False

    set_clause = ", ".join(f"{key} = :{key}" for key in data.keys())
    data["tank_ffe_id"] = tank_ffe_id

    query = text(f"""
        UPDATE tank_10kl_ffe_master
        SET {set_clause}
        WHERE tank_ffe_id = :tank_ffe_id
    """)

    result = db.execute(query, data)
    db.commit()

    return result.rowcount > 0
def delete_tank_10kl_ffe(db: Session, tank_ffe_id: int):
    query = text("""
        DELETE FROM tank_10kl_ffe_master
        WHERE tank_ffe_id = :tank_ffe_id
    """)
    result = db.execute(query, {"tank_ffe_id": tank_ffe_id})
    db.commit()
    return result.rowcount > 0
