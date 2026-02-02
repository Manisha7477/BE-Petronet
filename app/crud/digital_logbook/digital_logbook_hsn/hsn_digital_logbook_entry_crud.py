from sqlalchemy.orm import Session
from sqlalchemy import text

from app.schemas.digital_logbook.digital_logbook_hsn.hsn_digital_logbook_entry_schemas import HsnDigitalLogBookEntryCreate, HsnDigitalLogBookEntryUpdate


def create_hsn_entry(db: Session, payload: HsnDigitalLogBookEntryCreate):
    query = text("""
        INSERT INTO hsn_digital_logbook_entry (
            hsn_logbook_id,
            entry_time,
            location,
            dkn,
            ner,
            mlr,
            sv5,
            sv6,
            sv7   ,created_at,created_by ,updated_at ,updated_by

        )
        VALUES (
            :hsn_logbook_id,
            :entry_time,
            :location,
            :dkn,
            :ner,
            :mlr,
            :sv5,
            :sv6,
            :sv7,:created_at,:created_by ,:updated_at ,:updated_by

        )
        RETURNING hsn_entry_id
    """)

    result = db.execute(query, payload.dict())
    db.commit()
    return result.fetchone()[0]


def update_hsn_entry(db: Session, entry_id: int, payload: HsnDigitalLogBookEntryUpdate):
    query = text("""
        UPDATE hsn_digital_logbook_entry
        SET
            entry_time = COALESCE(:entry_time, entry_time),
            location   = COALESCE(:location, location),
            dkn        = COALESCE(:dkn, dkn),
            ner        = COALESCE(:ner, ner),
            mlr        = COALESCE(:mlr, mlr),
            sv5        = COALESCE(:sv5, sv5),
            sv6        = COALESCE(:sv6, sv6),
            sv7        = COALESCE(:sv7, sv7),
            created_at        = COALESCE(:created_at, created_at),
            created_by        = COALESCE(:created_by, created_by),
            updated_at        = COALESCE(:updated_at, updated_at),
            updated_by        = COALESCE(:updated_by, updated_by)

        WHERE hsn_entry_id = :entry_id
    """)

    params = payload.dict()
    params["entry_id"] = entry_id

    db.execute(query, params)
    db.commit()
    return True


def delete_hsn_entry(db: Session, entry_id: int):
    query = text("""
        DELETE FROM hsn_digital_logbook_entry
        WHERE hsn_entry_id = :entry_id
    """)

    db.execute(query, {"entry_id": entry_id})
    db.commit()
    return True

