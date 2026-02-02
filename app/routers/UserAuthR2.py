from datetime import datetime
import os
import shutil
from typing import List, Optional, Union
import urllib.parse
import uuid
from fastapi import APIRouter, Request, UploadFile, File, Form, HTTPException,BackgroundTasks
from pydantic import BaseModel
from sqlalchemy import text
from sqlalchemy.orm import Session
from fastapi import Depends
from app.crud.employees_info.employee_notifications_crud import handle_employee_update_notifications
from app.database import get_db
from app.models.MOC.StationModel import Station
from app.models.UserModel import User
from fastapi import APIRouter, Depends, Form, File, UploadFile, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import text
from typing import Optional, Union
from datetime import datetime
import json
import os
import shutil
import uuid
router = APIRouter(prefix="/api/usersProfile", tags=["Users crud for profile"])

UPLOAD_FOLDER = "files/users_file"


def make_download_url(path: str) -> str:
    if not path:
        return None

    base_url = os.getenv("BackEndPath")

    file_path = path.replace("\\", "/")

    if ":" in file_path:
        file_path = file_path.split(":", 1)[1]

    if file_path.startswith("/Petronet"):
        file_path = file_path.replace("/Petronet", "", 1)

    file_path = "/" + file_path.lstrip("/")
    encoded_path = urllib.parse.quote(file_path)

    return f"{base_url}{encoded_path}"


from fastapi import APIRouter, Depends, Form, File, UploadFile, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import text
from typing import Optional, Union
from datetime import datetime
import json
import os
import shutil
import uuid


INT_FIELDS = {
    "station_id",
    "supervisor_id",
    "contact_phone",
    "emergency_mobile",
}

def clean(v):
    return None if v in ["", " ", "null", "None", None] else v

def clean_field(field, value):
    value = clean(value)
    if value is None:
        return None

    if field in INT_FIELDS:
        try:
            return int(value)
        except:
            raise HTTPException(
                status_code=400,
                detail=f"Field '{field}' must be a number. Got '{value}'"
            )

    return value

def to_date(v):
    v = clean(v)
    if not v:
        return None

    for fmt in ("%Y-%m-%d", "%d-%m-%Y"):
        try:
            return datetime.strptime(v, fmt).date()
        except:
            pass

    raise HTTPException(
        status_code=400,
        detail=f"Invalid date format: {v}. Use YYYY-MM-DD or DD-MM-YYYY"
    )


def update_user_crud(db, user_id, user_data, file_paths):
    """
    Update user using SQL query with all data and file paths
    """
    try:
        # print("\n========== CRUD FUNCTION START ==========")
        # print(f"🔹 User ID: {user_id}")
        # print(f"🔹 User Data Keys: {list(user_data.keys())}")
        # print(f"🔹 File Paths: {file_paths}")

        # Check if user exists
        # print("\n🔹 Checking user existence in DB...")
        user_exists = db.execute(
            text("SELECT 1 FROM users WHERE user_id = :uid AND is_deleted = false"),
            {"uid": user_id}
        ).fetchone()

        # print("🔸 User exists:", bool(user_exists))

        if not user_exists:
            raise HTTPException(404, "User not found")

        # Build update fields
        sql_fields = {}
        
        # Add all user data fields (including None values)
        # print("\n🔹 PROCESSING USER DATA FIELDS:")
        for field, value in user_data.items():
            sql_fields[field] = value
            # print(f"  {field}: {value}")

        # Add file paths - ALWAYS include file fields (including None values)
        # print("\n🔹 PROCESSING FILE FIELDS:")
        for field, file_path in file_paths.items():
            sql_fields[field] = file_path
            # print(f"  {field}: {file_path}")

        # Build and execute SQL - update even if values are None
        if sql_fields:
            set_sql = ", ".join([f"{k} = :{k}" for k in sql_fields])
            params = {**sql_fields, "uid": user_id}

            # print("\n🔹 FINAL SQL FIELDS TO UPDATE:")
            # for k, v in sql_fields.items():
                # print(f"  {k}: {v}")

            sql = f"""
                UPDATE users
                SET {set_sql}
                WHERE user_id = :uid
            """

            # print("\n🔹 EXECUTING SQL UPDATE...")

            try:
                db.execute(text(sql), params)
                db.commit()
                # print("✅ UPDATE COMPLETED")
            except Exception as e:
                db.rollback()
                # print(f"❌ UPDATE FAILED: {e}")
                raise HTTPException(500, f"Database update failed: {e}")


        # print("========== CRUD FUNCTION END ==========\n")
        return True

    except Exception as e:
        db.rollback()
        # print(f"❌ CRUD ERROR: {e}")
        raise HTTPException(status_code=500, detail=f"Database error: {e}")


@router.get("/by-supervisor-for-drop-down/{user_id}")
def get_users_by_supervisor(
    user_id: int,
    db: Session = Depends(get_db)
):
    result = db.execute(
        text("""
            SELECT *
            FROM users
            WHERE supervisor_id = :supervisor_id
        """),
        {"supervisor_id": user_id}
    )

    rows = result.mappings().all()  # 🔥 KEY LINE

    return {
        "success": True,
        "count": len(rows),
        "data": rows
    }


# @router.put("/update")
# async def update_user(
#     user_id: int = Query(...),

#     # ---------------- BASIC INFO ----------------
#     username: Optional[str] = Form(None),
#     first_name: Optional[str] = Form(None),
#     last_name: Optional[str] = Form(None),
#     gender: Optional[str] = Form(None),
#     contact_phone: Optional[str] = Form(None),
#     emergency_mobile: Optional[str] = Form(None),
#     email: Optional[str] = Form(None),
#     personal_email: Optional[str] = Form(None),
#     comments: Optional[str] = Form(None),
#     is_employee: Optional[bool] = Form(None),

#     # ---------------- EMPLOYMENT ----------------
#     employee_code: Optional[str] = Form(None),
#     designation: Optional[str] = Form(None),
#     station_id: Optional[str] = Form(None),
#     grade: Optional[str] = Form(None),
#     supervisor_id: Optional[str] = Form(None),
#     sap_location_code: Optional[str] = Form(None),
#     employment_type: Optional[str] = Form(None),

#     # ---------------- DATES ----------------
#     date_of_joining: Optional[str] = Form(None),
#     dob: Optional[str] = Form(None),
#     probation_from: Optional[str] = Form(None),
#     probation_to: Optional[str] = Form(None),
#     permanent_from: Optional[str] = Form(None),

#     # ---------------- ADDRESS ----------------
#     current_address: Optional[str] = Form(None),
#     permanent_address: Optional[str] = Form(None),

#     # ---------------- IDENTITY ----------------
#     aadhaar: Optional[str] = Form(None),
#     pan: Optional[str] = Form(None),
#     driving_license: Optional[str] = Form(None),
#     passport: Optional[str] = Form(None),

#     # ---------------- BANK ----------------
#     bank_name: Optional[str] = Form(None),
#     changes_requested_in: Optional[str] = Form(None),
#     status: Optional[str] = Form(None),
#     branch_name: Optional[str] = Form(None),
#     account_number: Optional[str] = Form(None),
#     ifsc_code: Optional[str] = Form(None),
#     account_holder_name: Optional[str] = Form(None),
#     account_type: Optional[str] = Form(None),

#     # ---------------- FILES ----------------
#     current_address_proof: Union[UploadFile, str, None] = File(None),
#     permanent_address_proof: Union[UploadFile, str, None] = File(None),
#     aadhaar_file: Union[UploadFile, str, None] = File(None),
#     pan_file: Union[UploadFile, str, None] = File(None),
#     driving_license_file: Union[UploadFile, str, None] = File(None),
#     passport_file: Union[UploadFile, str, None] = File(None),
#     cancelled_cheque: Union[UploadFile, str, None] = File(None),

#     upload_document: List[UploadFile | str] | None = File(None),

#     background_tasks: BackgroundTasks = None,
#     db: Session = Depends(get_db)
# ):
#     try:
#         # -------------------------------------------------
#         # 1) FETCH OLD USER
#         # -------------------------------------------------
#         old_user = db.query(User).filter(User.user_id == user_id).first()
#         old_status = old_user.status if old_user else None
#         old_comments = old_user.comments if old_user else None

#         # -------------------------------------------------
#         # 2) COLLECT FORM DATA
#         # -------------------------------------------------
#         user_json = {
#             "username": username,
#             "first_name": first_name,
#             "last_name": last_name,
#             "gender": gender,
#             "contact_phone": contact_phone,
#             "emergency_mobile": emergency_mobile,
#             "email": email,
#             "personal_email": personal_email,
#             "comments": comments,
#             "employee_code": employee_code,
#             "designation": designation,
#             "station_id": station_id,
#             "grade": grade,
#             "is_employee": is_employee,
#             "supervisor_id": supervisor_id,
#             "sap_location_code": sap_location_code,
#             "employment_type": employment_type,
#             "date_of_joining": date_of_joining,
#             "dob": dob,
#             "probation_from": probation_from,
#             "probation_to": probation_to,
#             "permanent_from": permanent_from,
#             "current_address": current_address,
#             "permanent_address": permanent_address,
#             "aadhaar": aadhaar,
#             "pan": pan,
#             "driving_license": driving_license,
#             "passport": passport,
#             "bank_name": bank_name,
#             "changes_requested_in": changes_requested_in,
#             "status": status,
#             "branch_name": branch_name,
#             "account_number": account_number,
#             "ifsc_code": ifsc_code,
#             "account_holder_name": account_holder_name,
#             "account_type": account_type,
#         }

#         # -------------------------------------------------
#         # 3) FILE HANDLING
#         # -------------------------------------------------
#         def save_file(file_obj, field_name):
#             if not file_obj or isinstance(file_obj, str):
#                 return None
#             ext = os.path.splitext(file_obj.filename)[1]
#             name = f"{field_name}_{user_id}_{uuid.uuid4().hex}{ext}"
#             path = os.path.join(UPLOAD_FOLDER, "users", name)
#             os.makedirs(os.path.dirname(path), exist_ok=True)
#             with open(path, "wb") as buffer:
#                 shutil.copyfileobj(file_obj.file, buffer)
#             return path.replace("\\", "/")

#         def save_multiple_files(file_list, field_name):
#             saved = []
#             if not file_list:
#                 return saved
#             for i, f in enumerate(file_list):
#                 if isinstance(f, str) or not f:
#                     continue
#                 ext = os.path.splitext(f.filename)[1]
#                 name = f"{field_name}_{user_id}_{i}_{uuid.uuid4().hex}{ext}"
#                 path = os.path.join(UPLOAD_FOLDER, "users", name)
#                 os.makedirs(os.path.dirname(path), exist_ok=True)
#                 with open(path, "wb") as buffer:
#                     shutil.copyfileobj(f.file, buffer)
#                 saved.append(path.replace("\\", "/"))
#             return saved

#         file_paths = {
#             "current_address_proof": save_file(current_address_proof, "current_address_proof"),
#             "permanent_address_proof": save_file(permanent_address_proof, "permanent_address_proof"),
#             "aadhaar_file": save_file(aadhaar_file, "aadhaar_file"),
#             "pan_file": save_file(pan_file, "pan_file"),
#             "driving_license_file": save_file(driving_license_file, "driving_license_file"),
#             "passport_file": save_file(passport_file, "passport_file"),
#             "cancelled_cheque": save_file(cancelled_cheque, "cancelled_cheque"),
#             "upload_document": save_multiple_files(upload_document, "upload_document"),
#         }

#         # -------------------------------------------------
#         # 4) CLEAN & PREPARE USER DATA
#         # -------------------------------------------------
#         user_data = {}
#         text_fields = [
#             "username","first_name","last_name","gender","contact_phone",
#             "emergency_mobile","email","personal_email","employee_code",
#             "designation","station_id","grade","supervisor_id",
#             "sap_location_code","employment_type","current_address",
#             "permanent_address","aadhaar","pan","driving_license",
#             "passport","bank_name","changes_requested_in","status",
#             "branch_name","account_number","ifsc_code",
#             "account_holder_name","account_type","comments"
#         ]

#         for field in text_fields:
#             v = clean(user_json.get(field))
#             if v is not None:
#                 user_data[field] = clean_field(field, v)

#         date_fields = ["date_of_joining","dob","probation_from","probation_to","permanent_from"]
#         for field in date_fields:
#             dt = to_date(user_json.get(field))
#             if dt:
#                 user_data[field] = dt

#         # -------------------------------------------------
#         # 🔥 FIX: FORCE STATUS ON FIRST UPDATE
#         # -------------------------------------------------
#         if old_status in (None, "", "null"):
#             user_data["status"] = "Pending Approval"

#         # -------------------------------------------------
#         # 5) UPDATE USER
#         # -------------------------------------------------
#         update_user_crud(db, user_id, user_data, file_paths)

#         # -------------------------------------------------
#         # 6) FETCH NEW USER
#         # -------------------------------------------------
#         new_user = db.query(User).filter(User.user_id == user_id).first()
#         new_status = new_user.status
#         employee_username = new_user.username

#         # -------------------------------------------------
#         # 7) DETECT CHANGED SECTIONS
#         # -------------------------------------------------
#         section_map = {
#             "Basic Info": ["username","first_name","last_name","gender","contact_phone",
#                            "emergency_mobile","email","personal_email"],
#             "Address": ["current_address","permanent_address",
#                         "current_address_proof","permanent_address_proof"],
#             "Bank Account": ["bank_name","branch_name","account_number","ifsc_code",
#                              "account_holder_name","account_type","cancelled_cheque"],
#             "Identity Proof": ["aadhaar","pan","driving_license","passport",
#                                "aadhaar_file","pan_file","driving_license_file","passport_file"]
#         }

#         changed_sections = []
#         for sec, fields in section_map.items():
#             for f in fields:
#                 if f in user_data or (f in file_paths and file_paths[f]):
#                     changed_sections.append(sec)
#                     break

#         changed_sections = list(dict.fromkeys(changed_sections))

#         # -------------------------------------------------
#         # 8) TRIGGER NOTIFICATIONS
#         # -------------------------------------------------
#         await handle_employee_update_notifications(
#             db=db,
#             old_status=old_status,
#             new_status=new_status,
#             old_comments=old_comments,
#             new_comments=new_user.comments,
#             employee_username=employee_username,
#             changed_sections=changed_sections,
#             bg=background_tasks
#         )

#         return {"status": True, "message": "User updated successfully"}

#     except Exception as e:
#         raise HTTPException(status_code=500, detail=f"Internal server error: {e}")


def clean(value):
    if value is None:
        return None
    if isinstance(value, str):
        value = value.strip()
        return value if value != "" else None
    return value  # bool, int, etc.


def to_date(value):
    if not value:
        return None
    return datetime.strptime(value, "%Y-%m-%d").date()


def save_file(file: UploadFile, user_id: int, field: str):
    ext = os.path.splitext(file.filename)[1]
    name = f"{field}_{user_id}_{uuid.uuid4().hex}{ext}"
    path = os.path.join(UPLOAD_FOLDER, "users", name)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    return path.replace("\\", "/")


# ===================== ENDPOINT =====================

@router.put("/update")
async def update_user(
    user_id: int = Query(...),

    # -------- BASIC INFO --------
    username: Optional[str] = Form(None),
    first_name: Optional[str] = Form(None),
    last_name: Optional[str] = Form(None),
    gender: Optional[str] = Form(None),
    contact_phone: Optional[str] = Form(None),
    emergency_mobile: Optional[str] = Form(None),
    email: Optional[str] = Form(None),
    personal_email: Optional[str] = Form(None),
    comments: Optional[str] = Form(None),
    is_employee: Optional[bool] = Form(None),

    # -------- EMPLOYMENT --------
    employee_vendor_code: Optional[str] = Form(None),
    employee_code: Optional[str] = Form(None),
    designation: Optional[str] = Form(None),
    station_id: Optional[str] = Form(None),
    grade: Optional[str] = Form(None),
    supervisor_id: Optional[str] = Form(None),
    sap_location_code: Optional[str] = Form(None),
    employment_type: Optional[str] = Form(None),
    status: Optional[str] = Form(None),

    # -------- DATES --------
    date_of_joining: Optional[str] = Form(None),
    dob: Optional[str] = Form(None),
    probation_from: Optional[str] = Form(None),
    probation_to: Optional[str] = Form(None),
    permanent_from: Optional[str] = Form(None),

    # -------- ADDRESS --------
    current_address: Optional[str] = Form(None),
    permanent_address: Optional[str] = Form(None),

    # -------- IDENTITY --------
    aadhaar: Optional[str] = Form(None),
    pan: Optional[str] = Form(None),
    driving_license: Optional[str] = Form(None),
    passport: Optional[str] = Form(None),

    # -------- BANK --------
    bank_name: Optional[str] = Form(None),
    branch_name: Optional[str] = Form(None),
    account_number: Optional[str] = Form(None),
    ifsc_code: Optional[str] = Form(None),
    account_holder_name: Optional[str] = Form(None),
    account_type: Optional[str] = Form(None),

    # -------- FILES --------
    current_address_proof: Optional[UploadFile] = File(None),
    permanent_address_proof: Optional[UploadFile] = File(None),
    aadhaar_file: Optional[UploadFile] = File(None),
    pan_file: Optional[UploadFile] = File(None),
    driving_license_file: Optional[UploadFile] = File(None),
    passport_file: Optional[UploadFile] = File(None),
    cancelled_cheque: Optional[UploadFile] = File(None),

    db: Session = Depends(get_db)
):
    try:
        user = db.query(User).filter(User.user_id == user_id).first()
        if not user:
            raise HTTPException(404, "User not found")

        print("\n========== UPDATE DEBUG START ==========")
        print(f"USER ID: {user_id}")

        # -------- TEXT / BOOL FIELDS --------
        fields = {
            "username": username,
            "first_name": first_name,
            "last_name": last_name,
            "gender": gender,
            "contact_phone": contact_phone,
            "emergency_mobile": emergency_mobile,
            "email": email,
            "personal_email": personal_email,
            "comments": comments,
            "is_employee": is_employee,
            "employee_code": employee_code,
            "designation": designation,
            "station_id": station_id,
            "grade": grade,
            "supervisor_id": supervisor_id,
            "employee_vendor_code":employee_vendor_code,
            "sap_location_code": sap_location_code,
            "employment_type": employment_type,
            "status": status,
            "current_address": current_address,
            "permanent_address": permanent_address,
            "aadhaar": aadhaar,
            "pan": pan,
            "driving_license": driving_license,
            "passport": passport,
            "bank_name": bank_name,
            "branch_name": branch_name,
            "account_number": account_number,
            "ifsc_code": ifsc_code,
            "account_holder_name": account_holder_name,
            "account_type": account_type,
        }

        for field, incoming in fields.items():
            if incoming is None:
                continue

            old_value = getattr(user, field)
            new_value = clean(incoming)

            print(f"\nFIELD: {field}")
            print(f"  OLD : {old_value!r}")
            print(f"  NEW : {new_value!r}")

            setattr(user, field, new_value)

        # -------- DATE FIELDS --------
        date_fields = {
            "date_of_joining": date_of_joining,
            "dob": dob,
            "probation_from": probation_from,
            "probation_to": probation_to,
            "permanent_from": permanent_from,
        }

        for field, incoming in date_fields.items():
            if incoming is None:
                continue

            old_value = getattr(user, field)
            new_value = to_date(incoming)

            print(f"\nDATE FIELD: {field}")
            print(f"  OLD : {old_value}")
            print(f"  NEW : {new_value}")

            setattr(user, field, new_value)

        # -------- FILE FIELDS --------
        file_fields = {
            "current_address_proof": current_address_proof,
            "permanent_address_proof": permanent_address_proof,
            "aadhaar_file": aadhaar_file,
            "pan_file": pan_file,
            "driving_license_file": driving_license_file,
            "passport_file": passport_file,
            "cancelled_cheque": cancelled_cheque,
        }

        for field, file in file_fields.items():
            if not file:
                continue

            old_value = getattr(user, field)
            new_value = save_file(file, user_id, field)

            print(f"\nFILE FIELD: {field}")
            print(f"  OLD : {old_value}")
            print(f"  NEW : {new_value}")

            setattr(user, field, new_value)

        # -------- COMMIT --------
        print("\n========== COMMITTING ==========")
        db.commit()
        db.refresh(user)

        print("\n========== FINAL VALUES ==========")
        for field in fields.keys():
            print(f"{field}: {getattr(user, field)!r}")
        for field in date_fields.keys():
            print(f"{field}: {getattr(user, field)}")

        print("========== UPDATE DEBUG END ==========\n")

        return {"status": True, "message": "User updated successfully"}

    except HTTPException:
        raise
    except Exception as e:
        import traceback
        print(traceback.format_exc())
        raise HTTPException(500, "Internal server error")


def get_station_name(db: Session, station_id: int | None):
    if not station_id:
        return None
    station = db.query(Station).filter(Station.station_id == station_id).first()
    return station.station_name if station else None


def get_supervisor_name(db: Session, supervisor_id: int | None):
    if not supervisor_id:
        return None
    supervisor = db.query(User).filter(User.user_id == supervisor_id).first()
    if supervisor:
        return f"{supervisor.first_name} {supervisor.last_name}".strip()
    return None

@router.get("/{user_id}")
def get_user_by_id(user_id: int, db: Session = Depends(get_db)):
    user = (
        db.query(User)
        .filter(User.user_id == user_id, User.is_deleted == False)
        .first()
    )

    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    # Extra fields
    station_name = get_station_name(db, user.station_id)
    supervisor_name = get_supervisor_name(db, user.supervisor_id)

    def file_link(path):
        return make_download_url(path) if path else None

    # NEW: Function to handle multiple file paths (comma-separated)
    def multiple_file_links(paths_string):
        if not paths_string:
            return []
        
        # Split by comma and process each path
        paths = [p.strip() for p in paths_string.split(',') if p.strip()]
        return [make_download_url(path) for path in paths]

    return {
        "user_id": user.user_id,
        "username": user.username,
        "first_name": user.first_name,
        "last_name": user.last_name,
        "gender": user.gender,
        "contact_phone": user.contact_phone,
        "emergency_mobile": user.emergency_mobile,
        "personal_email": user.personal_email,
        "employee_code":user.employee_code,
        "email": user.email,
        "personal_email": user.personal_email,

        "employee_code": user.employee_code,
        "designation": user.designation,
        "station_id": user.station_id,
        "station_name": station_name,              # NEW
        "supervisor_id": user.supervisor_id,
        "supervisor_name": supervisor_name,        # NEW
        "grade": user.grade,
        "sap_location_code": user.sap_location_code,
        "employment_type": user.employment_type,
        "job_type": user.employment_type,          # NEW

        "date_of_joining": user.date_of_joining,
        "joining_date": user.date_of_joining,      # NEW
        "dob": user.dob,
        "probation_from": user.probation_from,
        "probation_to": user.probation_to,
        "permanent_from": user.permanent_from,

        "current_address": user.current_address,
        "current_address_proof": file_link(user.current_address_proof),
        "permanent_address": user.permanent_address,
        "permanent_address_proof": file_link(user.permanent_address_proof),

        "changes_requested_in": user.changes_requested_in,
        "status": user.status,
        "aadhaar": user.aadhaar,
        "aadhaar_file": file_link(user.aadhaar_file),
        "pan": user.pan,
        "pan_file": file_link(user.pan_file),
        "driving_license": user.driving_license,
        "driving_license_file": file_link(user.driving_license_file),
        "passport": user.passport,
        "passport_file": file_link(user.passport_file),

        "bank_name": user.bank_name,
        "branch_name": user.branch_name,
        "account_number": user.account_number,
        "ifsc_code": user.ifsc_code,
        "account_holder_name": user.account_holder_name,
        "account_type": user.account_type,
        "cancelled_cheque": file_link(user.cancelled_cheque),
            "profile_pic":file_link(user.profile_pic),
        # NEW: Multiple upload documents
        "upload_document": multiple_file_links(user.upload_document),

        "finance": user.finance,
        "asset_declaration": user.asset_declaration,
        "family_members": user.family_members,
        "form_12c": user.form_12c,
        "vehicles":user.vehicles,
        "role": user.role,
    }

@router.get("/")
def get_all_users(db: Session = Depends(get_db)):
    users = db.query(User).filter(User.is_deleted == False).all()

    result = []

    def file_link(path):
        return make_download_url(path) if path else None

    # NEW: Function to handle multiple file paths (comma-separated)
    def multiple_file_links(paths_string):
        if not paths_string:
            return []
        
        # Split by comma and process each path
        paths = [p.strip() for p in paths_string.split(',') if p.strip()]
        return [make_download_url(path) for path in paths]

    for user in users:

        station_name = get_station_name(db, user.station_id)
        supervisor_name = get_supervisor_name(db, user.supervisor_id)

        result.append({
            "user_id": user.user_id,
            "username": user.username,
            "first_name": user.first_name,
            "last_name": user.last_name,
            "gender": user.gender,
            "contact_phone": user.contact_phone,
            "emergency_mobile": user.emergency_mobile,

            "email": user.email,
            "personal_email": user.personal_email,

            "employee_code": user.employee_code,
            "designation": user.designation,
            "station_id": user.station_id,
            "station_name": station_name,           # NEW
            "supervisor_id": user.supervisor_id,
            "supervisor_name": supervisor_name,     # NEW
            "grade": user.grade,
            "sap_location_code": user.sap_location_code,
            "employment_type": user.employment_type,
            "job_type": user.employment_type,       # NEW
            "changes_requested_in": user.changes_requested_in,
            "status": user.status,
            "date_of_joining": user.date_of_joining,
            "joining_date": user.date_of_joining,   # NEW
            "dob": user.dob,
            "probation_from": user.probation_from,
            "probation_to": user.probation_to,
            "permanent_from": user.permanent_from,
            "profile_pic":file_link(user.profile_pic),
            "current_address": user.current_address,
            "current_address_proof": file_link(user.current_address_proof),
            "permanent_address": user.permanent_address,
            "permanent_address_proof": file_link(user.permanent_address_proof),

            "aadhaar": user.aadhaar,
            "aadhaar_file": file_link(user.aadhaar_file),
            "pan": user.pan,
            "pan_file": file_link(user.pan_file),
            "driving_license": user.driving_license,
            "driving_license_file": file_link(user.driving_license_file),
            "passport": user.passport,
            "passport_file": file_link(user.passport_file),

            "bank_name": user.bank_name,
            "branch_name": user.branch_name,
            "account_number": user.account_number,
            "ifsc_code": user.ifsc_code,
            "account_holder_name": user.account_holder_name,
            "account_type": user.account_type,
            "cancelled_cheque": file_link(user.cancelled_cheque),

            # NEW: Multiple upload documents
            "upload_document": multiple_file_links(user.upload_document),

            "finance": user.finance,
            "asset_declaration": user.asset_declaration,
            "family_members": user.family_members,
            "form_12c": user.form_12c,
            "role": user.role,
        })

    return result
@router.put("/profile-pic/{user_id}")
def update_profile_pic(
    user_id: int,
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    # 1️⃣ Validate image type
    if file.content_type not in (
        "image/jpeg",
        "image/png",
        "image/jpg"
    ):
        raise HTTPException(
            status_code=400,
            detail="Only JPG and PNG images are allowed"
        )

    # 2️⃣ Ensure directory exists
    upload_dir = "files/employee_dp"
    os.makedirs(upload_dir, exist_ok=True)

    # 3️⃣ Generate unique file name
    file_ext = os.path.splitext(file.filename)[1]
    file_name = f"{uuid.uuid4()}{file_ext}"
    file_path = f"{upload_dir}/{file_name}"

    # 4️⃣ Save file
    with open(file_path, "wb") as f:
        f.write(file.file.read())

    # 5️⃣ Update DB (PURE SQL)
    result = db.execute(
        text("""
            UPDATE users
            SET profile_pic = :profile_pic
            WHERE user_id = :user_id
            RETURNING user_id, profile_pic
        """),
        {
            "profile_pic": file_path,
            "user_id": user_id
        }
    ).mappings().first()

    if not result:
        raise HTTPException(
            status_code=404,
            detail="User not found"
        )

    db.commit()

    return {
        "success": True,
        "message": "Profile picture updated successfully",
        "data": result
    }
