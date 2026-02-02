# app/crud/erv_logbook_crud.py
from sqlalchemy.orm import Session
from sqlalchemy import text
from app.schemas.digital_logbook.digital_erv_logbook.erv_logbook_master_schema import (
    ErvLogbookCreate,
    ErvLogbookUpdate
)


def create_erv_logbook(db: Session, payload: ErvLogbookCreate):
    query = text("""
        INSERT INTO erv_logbook_master (
            station,
            station_in_charge,
            shift,
            start_time,
            logbook_date   ,created_at,created_by ,updated_at ,updated_by

        )
        VALUES (
            :station,
            :station_in_charge,
            :shift,
            :start_time,
            :logbook_date,:created_at,:created_by ,:updated_at ,:updated_by

        )
        RETURNING erv_id
    """)

    result = db.execute(query, payload.model_dump())
    db.commit()
    return result.fetchone()[0]


def update_erv_logbook(
    db: Session,
    erv_id: int,
    payload: ErvLogbookUpdate
):
    data = payload.model_dump(exclude_unset=True)

    if not data:
        return False

    set_clause = ", ".join([f"{key} = :{key}" for key in data.keys()])
    data["erv_id"] = erv_id

    query = text(f"""
        UPDATE erv_logbook_master
        SET {set_clause}
        WHERE erv_id = :erv_id
    """)

    db.execute(query, data)
    db.commit()
    return True


def delete_erv_logbook(db: Session, erv_id: int):
    query = text("""
        DELETE FROM erv_logbook_master
        WHERE erv_id = :erv_id
    """)
    result = db.execute(query, {"erv_id": erv_id})
    db.commit()
    return result.rowcount > 0
