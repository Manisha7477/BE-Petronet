# app/crud/ner_digital_logbook_crud.py
from sqlalchemy.orm import Session
from sqlalchemy import text
from app.schemas.digital_logbook.digital_logbook_ner.ner_digital_logbook_schema import (
    NerDigitalLogBookCreate,
    NerDigitalLogBookUpdate
)


def create_ner_digital_logbook(db: Session, payload: NerDigitalLogBookCreate):
    query = text("""
        INSERT INTO ner_digital_logbook (
            logbook_ref_no,
            station,
            station_in_charge,
            shift,
            log_date,
            start_time,
            handed_over_by,
            taken_over_by,
            is_shift_closed   ,created_at,created_by ,updated_at ,updated_by

        )
        VALUES (
            :logbook_ref_no,
            :station,
            :station_in_charge,
            :shift,
            :log_date,
            :start_time,
            :handed_over_by,
            :taken_over_by,
            :is_shift_closed,:created_at,:created_by ,:updated_at ,:updated_by

        )
        RETURNING ner_logbook_id
    """)

    result = db.execute(query, payload.model_dump())
    db.commit()
    return result.fetchone()[0]


def update_ner_digital_logbook(
    db: Session,
    ner_logbook_id: int,
    payload: NerDigitalLogBookUpdate
):
    data = payload.model_dump(exclude_unset=True)
    if not data:
        return False

    set_clause = ", ".join([f"{key} = :{key}" for key in data.keys()])
    data["ner_logbook_id"] = ner_logbook_id

    query = text(f"""
        UPDATE ner_digital_logbook
        SET {set_clause}
        WHERE ner_logbook_id = :ner_logbook_id
    """)

    db.execute(query, data)
    db.commit()
    return True


def delete_ner_digital_logbook(db: Session, ner_logbook_id: int):
    query = text("""
        DELETE FROM ner_digital_logbook
        WHERE ner_logbook_id = :ner_logbook_id
    """)
    result = db.execute(query, {"ner_logbook_id": ner_logbook_id})
    db.commit()
    return result.rowcount > 0
