from datetime import date, timedelta
import json
from sqlalchemy.orm import Session
from sqlalchemy import text

from app.crud.employees_info.user_finance_crud import make_download_url
from app.database import SessionLocal


# ---------------------------------------------------------
# Helper: Convert raw leave record into downloadable URLs
# ---------------------------------------------------------

def fix_document_paths(record):
    """Convert document_path into downloadable URL."""
    if not record:
        return record

    if "leave_header" in record:
        header = record["leave_header"]

        # SINGLE DOCUMENT FILE
        doc = header.get("document_path")
        if doc:
            header["document_path"] = make_download_url(doc)

    return record


# ---------------------------------------------------------
# Helper: Handle SQL result (string JSON or parsed JSON)
# ---------------------------------------------------------

def process_result(raw_json):
    """
    Handles BOTH:
    - JSON strings from PostgreSQL
    - Already-parsed Python dict/list returned by FastAPI/SQLAlchemy
    """

    if raw_json is None:
        return None

    # CASE 1: Already a list/dict -> process directly
    if isinstance(raw_json, list):
        return [fix_document_paths(item) for item in raw_json]

    if isinstance(raw_json, dict):
        return fix_document_paths(raw_json)

    # CASE 2: JSON string -> parse it
    try:
        data = json.loads(raw_json)
    except Exception:
        return raw_json  # Not JSON, return as-is

    if isinstance(data, list):
        return [fix_document_paths(item) for item in data]

    if isinstance(data, dict):
        return fix_document_paths(data)

    return data


# ---------------------------------------------------------
# CRUD FUNCTIONS
# ---------------------------------------------------------

def crud_my_leaves(db: Session, user_id: int):
    sql = text("SELECT get_leave_list('MY', :uid, NULL) AS data")
    raw = db.execute(sql, {"uid": user_id}).scalar()
    return process_result(raw)


def crud_subordinate_leaves(db: Session, supervisor_id: int):
    sql = text("""
        SELECT *
        FROM hr_leave_application
        WHERE supervisor_id = :supervisor_id
    """)
    result = db.execute(sql, {"supervisor_id": supervisor_id}).mappings().all()
    return result


def crud_all_leaves(db: Session):
    sql = text("SELECT get_leave_list('ALL', NULL, NULL) AS data")
    raw = db.execute(sql).scalar()
    return process_result(raw)


def crud_leave_by_id(db: Session, leave_id: int):
    sql = text("SELECT get_leave_list('ONE', NULL, :lid) AS data")
    raw = db.execute(sql, {"lid": leave_id}).scalar()
    return process_result(raw)


