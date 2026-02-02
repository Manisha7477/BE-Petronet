# app/crud/tank_10kl_ffe_entry_crud.py
from sqlalchemy.orm import Session
from sqlalchemy import text
from app.schemas.digital_logbook.digital_10K_tank.tank_10kl_ffe_entry_schema import (
    Tank10KLFfeEntryCreate,
    Tank10KLFfeEntryUpdate
)


def create_tank_10kl_ffe_entry(db: Session, payload: Tank10KLFfeEntryCreate):
    query = text("""
        INSERT INTO tank_10kl_ffe_entry (
            master_id,
            opening_dip, opening_qty,
            qtv_10kl, received_250kva,
            fe_01, fe_02, fe_03,
            sv_08, ip, sv_09, sv_10,
            final_dip, final_qty,created_at,created_by ,updated_at ,updated_by
        )
        VALUES (
            :master_id,
            :opening_dip, :opening_qty,
            :qtv_10kl, :received_250kva,
            :fe_01, :fe_02, :fe_03,
            :sv_08, :ip, :sv_09, :sv_10,
            :final_dip, :final_qty,:created_at,:created_by ,:updated_at ,:updated_by
        )
        RETURNING tank_ffe_entry_id
    """)

    result = db.execute(query, payload.model_dump())
    db.commit()
    return result.fetchone()[0]


def update_tank_10kl_ffe_entry(
    db: Session,
    tank_ffe_entry_id: int,
    payload: Tank10KLFfeEntryUpdate
):
    data = payload.model_dump(exclude_unset=True)

    if not data:
        return False

    set_clause = ", ".join([f"{key} = :{key}" for key in data.keys()])
    data["tank_ffe_entry_id"] = tank_ffe_entry_id

    query = text(f"""
        UPDATE tank_10kl_ffe_entry
        SET {set_clause}
        WHERE tank_ffe_entry_id = :tank_ffe_entry_id
    """)

    db.execute(query, data)
    db.commit()
    return True


def delete_tank_10kl_ffe_entry(db: Session, tank_ffe_entry_id: int):
    query = text("""
        DELETE FROM tank_10kl_ffe_entry
        WHERE tank_ffe_entry_id = :tank_ffe_entry_id
    """)
    result = db.execute(query, {"tank_ffe_entry_id": tank_ffe_entry_id})
    db.commit()
    return result.rowcount > 0
