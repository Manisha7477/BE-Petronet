# app/routers/employee_family.py
from datetime import date, datetime
import os
import shutil
from typing import Union
from fastapi import APIRouter, BackgroundTasks, Depends, File, Form, HTTPException, UploadFile
from sqlalchemy import text
from sqlalchemy.orm import Session
from app.database import get_db
from app.crud.employees_info.employee_family_crud import (
    get_all_family_members,
    get_family_member_by_id,
    get_family_members_by_user_id,
)
from app.models.UserModel import User
from app.routers.UserAuthR2 import make_download_url
from app.schemas.employees_info.employee_family_schemas import EmployeeFamilyResponse

router = APIRouter(prefix="/api/employee-family", tags=["Employee Family"])

UPLOAD_DIR = "files/employee_family"
os.makedirs(UPLOAD_DIR, exist_ok=True)
def serialize_family(row):
    """Convert DB dict → API dict with downloadable document link."""
    if not row:
        return None

    return {
        "ef_id": row.get("ef_id"),
        "relation": row.get("relation"),
        "full_name": row.get("full_name"),
        "dob": row.get("dob"),
        "document": make_download_url(row.get("document")),
        "user_id": row.get("user_id"),
        "gender": row.get("gender"),
        "place_of_birth": row.get("place_of_birth"),
        "date_of_marriage": row.get("date_of_marriage"),
    }


# -----------------------------
# GET ALL
# -----------------------------
@router.get("/")
def route_get_all(db: Session = Depends(get_db)):
    rows = get_all_family_members(db)
    return [serialize_family(row) for row in rows]


# -----------------------------
# GET BY FAMILY MEMBER ID
# -----------------------------
@router.get("/{ef_id}")
def route_get_by_id(ef_id: int, db: Session = Depends(get_db)):
    row = get_family_member_by_id(db, ef_id)
    return serialize_family(row)


# -----------------------------
# GET BY USER ID
# -----------------------------
@router.get("/user/{user_id}")
def route_get_by_user(user_id: int, db: Session = Depends(get_db)):
    rows = get_family_members_by_user_id(db, user_id)
    return [serialize_family(row) for row in rows]


@router.post("/crud")
async def employee_family_crud(
    ef_id: str | None = Form(None),
    user_id: int = Form(...),
    relation: str | None = Form(None),
    full_name: str | None = Form(None),
    dob: str | None = Form(None),
    gender: str | None = Form(None),
    place_of_birth: str | None = Form(None),
    date_of_marriage: str | None = Form(None),
    file: UploadFile | None = File(None),
    background_tasks: BackgroundTasks = None,
    db: Session = Depends(get_db)
):

    # ---------------------------------------------------------
    # STEP 1 ― VALIDATE ef_id
    # ---------------------------------------------------------
    if ef_id == "" or ef_id is None:
        ef_id = None
    else:
        try:
            ef_id = int(ef_id)
        except:
            raise HTTPException(400, "ef_id must be an integer")

    # ---------------------------------------------------------
    # STEP 2 ― Parse Dates
    # ---------------------------------------------------------
    dob_value = None
    if dob:
        dob_value = datetime.strptime(dob, "%Y-%m-%d").date()

    dom_value = None
    if date_of_marriage:
        dom_value = datetime.strptime(date_of_marriage, "%Y-%m-%d").date()

    # ---------------------------------------------------------
    # STEP 3 ― File Upload
    # ---------------------------------------------------------
    file_path = None
    if file:
        os.makedirs(UPLOAD_DIR, exist_ok=True)
        file_path = os.path.join(UPLOAD_DIR, file.filename)
        with open(file_path, "wb") as f:
            shutil.copyfileobj(file.file, f)

    # ---------------------------------------------------------
    # STEP 4 ― Build Payload
    # ---------------------------------------------------------
    payload = {
        "user_id": user_id,
        "relation": relation,
        "full_name": full_name,
        "dob": dob_value,
        "gender": gender,
        "place_of_birth": place_of_birth,
        "date_of_marriage": dom_value,
    }

    if file_path:
        payload["document"] = file_path

    # ---------------------------------------------------------
    # STEP 5 ― GET OLD USER STATUS + COMMENTS
    # ---------------------------------------------------------
    old_user = db.query(User).filter(User.user_id == user_id).first()
    old_status = old_user.status
    old_comments = old_user.comments

    # ---------------------------------------------------------
    # STEP 6 ― UPDATE CASE (PUT)
    # ---------------------------------------------------------
    if ef_id:
        payload_clean = {k: v for k, v in payload.items() if v is not None}
        payload_clean["ef_id"] = ef_id

        sql = text(f"""
            UPDATE employee_family
            SET {", ".join([f"{k} = :{k}" for k in payload_clean if k != "ef_id"])}
            WHERE ef_id = :ef_id
            RETURNING *;
        """)

        row = db.execute(sql, payload_clean).fetchone()
        db.commit()

        if not row:
            raise HTTPException(404, "Family record not found")

        # -----------------------------------------------------
        # UPDATE USER STATUS FOR FAMILY SECTION
        # -----------------------------------------------------
        new_status = "Pending Approval Family"
        db.query(User).filter(User.user_id == user_id).update({"status": new_status})
        db.commit()

        # -----------------------------------------------------
        # SEND NOTIFICATION (SECTION SPECIFIC)
        # -----------------------------------------------------
        from app.crud.employees_info.employee_notifications_crud import handle_employee_update_notifications

        await handle_employee_update_notifications(
            db=db,
            old_status=old_status,
            new_status=new_status,
            old_comments=old_comments,
            new_comments=old_comments,
            employee_username=old_user.username,
            changed_sections=["Family"],
            bg=background_tasks
        )

        return dict(row._mapping)

    # ---------------------------------------------------------
    # STEP 7 ― INSERT CASE (POST)
    # ---------------------------------------------------------
    payload_clean = {k: v for k, v in payload.items() if v is not None}

    sql = text(f"""
        INSERT INTO employee_family ({", ".join(payload_clean.keys())})
        VALUES ({", ".join([f":{k}" for k in payload_clean])})
        RETURNING *;
    """)

    row = db.execute(sql, payload_clean).fetchone()
    db.commit()

    # ---------------------------------------------------------
    # INSERT ALSO NEEDS FIRST-TIME NOTIFICATION
    # ---------------------------------------------------------
    new_status = "Pending Approval Family"
    db.query(User).filter(User.user_id == user_id).update({"status": new_status})
    db.commit()

    from app.crud.employees_info.employee_notifications_crud import handle_employee_update_notifications

    await handle_employee_update_notifications(
        db=db,
        old_status=old_status,
        new_status=new_status,
        old_comments=old_comments,
        new_comments=old_comments,
        employee_username=old_user.username,
        changed_sections=["Family"],
        bg=background_tasks
    )

    return dict(row._mapping)








