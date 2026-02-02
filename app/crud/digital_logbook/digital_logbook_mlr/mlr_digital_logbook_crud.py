from sqlalchemy.orm import Session
from sqlalchemy import text

from app.schemas.digital_logbook.digital_logbook_mlr.mlr_digital_logbook_schemas import MlrDigitalLogBookCreate, MlrDigitalLogBookUpdate


def create_mlr_logbook(db: Session, payload: MlrDigitalLogBookCreate):
    query = text("""
        INSERT INTO mlr_digital_logbook (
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
        RETURNING mlr_logbook_id
    """)

    result = db.execute(query, payload.dict())
    db.commit()
    return result.fetchone()[0]


def update_mlr_logbook(db: Session, logbook_id: int, payload: MlrDigitalLogBookUpdate):
    query = text("""
        UPDATE mlr_digital_logbook
        SET
            logbook_ref_no    = COALESCE(:logbook_ref_no, logbook_ref_no),
            station           = COALESCE(:station, station),
            station_in_charge = COALESCE(:station_in_charge, station_in_charge),
            shift             = COALESCE(:shift, shift),
            log_date          = COALESCE(:log_date, log_date),
            start_time        = COALESCE(:start_time, start_time),
            handed_over_by    = COALESCE(:handed_over_by, handed_over_by),
            taken_over_by     = COALESCE(:taken_over_by, taken_over_by),
            is_shift_closed   = COALESCE(:is_shift_closed, is_shift_closed)
                 ,created_at= COALESCE(:created_at, created_at),created_by= COALESCE(:created_by, created_by),updated_at= COALESCE(:updated_at, updated_at),updated_by= COALESCE(:updated_by, updated_by)

        WHERE mlr_logbook_id = :mlr_logbook_id
    """)

    params = payload.dict()
    params["mlr_logbook_id"] = logbook_id

    db.execute(query, params)
    db.commit()
    return True


def delete_mlr_logbook(db: Session, logbook_id: int):
    query = text("""
        DELETE FROM mlr_digital_logbook
        WHERE mlr_logbook_id = :mlr_logbook_id
    """)

    db.execute(query, {"mlr_logbook_id": logbook_id})
    db.commit()
    return True
