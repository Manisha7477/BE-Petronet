from sqlalchemy.orm import Session
from sqlalchemy import text

from app.schemas.digital_logbook.digital_logbook_dkn.dkn_digital_logbook_schemas import DknDigitalLogBookCreate, DknDigitalLogBookUpdate


def create_logbook(db: Session, payload: DknDigitalLogBookCreate):
    query = text("""
        INSERT INTO dkn_digital_logbook (
            station,
            station_in_charge,
            shift,
            logbook_ref_no,
            log_date,
            start_time,
            handed_over_by,
            taken_over_by,
            is_shift_closed   ,created_at,created_by ,updated_at ,updated_by

        )
        VALUES (
            :station,
            :station_in_charge,
            :shift,
            :logbook_ref_no,
            :log_date,
            :start_time,
            :handed_over_by,
            :taken_over_by,
            :is_shift_closed,:created_at,:created_by ,:updated_at ,:updated_by

        )
        RETURNING dkn_logbook_id
    """)

    result = db.execute(query, payload.dict())
    db.commit()
    return result.fetchone()[0]


def update_logbook(db: Session, logbook_id: int, payload: DknDigitalLogBookUpdate):
    query = text("""
        UPDATE dkn_digital_logbook
        SET
            station = COALESCE(:station, station),
            station_in_charge = COALESCE(:station_in_charge, station_in_charge),
            shift = COALESCE(:shift, shift),
            logbook_ref_no = COALESCE(:logbook_ref_no, logbook_ref_no),
            log_date = COALESCE(:log_date, log_date),
            start_time = COALESCE(:start_time, start_time),
            handed_over_by = COALESCE(:handed_over_by, handed_over_by),
            taken_over_by = COALESCE(:taken_over_by, taken_over_by),
            is_shift_closed = COALESCE(:is_shift_closed, is_shift_closed),
                             created_at       = COALESCE(:created_at, created_at),
            created_by       = COALESCE(:created_by, created_by),
            updated_at       = COALESCE(:updated_at, updated_at),
            updated_by       = COALESCE(:updated_by, updated_by)
        WHERE dkn_logbook_id = :logbook_id
    """)

    params = payload.dict()
    params["logbook_id"] = logbook_id

    db.execute(query, params)
    db.commit()
    return True


def delete_logbook(db: Session, logbook_id: int):
    query = text("""
        DELETE FROM dkn_digital_logbook
        WHERE dkn_logbook_id = :logbook_id
    """)

    db.execute(query, {"logbook_id": logbook_id})
    db.commit()
    return True
