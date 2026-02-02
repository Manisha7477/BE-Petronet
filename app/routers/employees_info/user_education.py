import os
import uuid
from fastapi import APIRouter, BackgroundTasks, Depends, File, Form, HTTPException, UploadFile
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.crud.employees_info.employee_education import create_education, get_all_educations, get_educations_by_user_id, update_education
from app.crud.employees_info.employee_notifications_crud import handle_employee_update_notifications
from app.database import get_db
from app.models.UserModel import User
from app.schemas.employees_info.user_education import UserEducationCreate, UserEducationOut, UserEducationUpdate



router = APIRouter(prefix="/api/education", tags=["User Education"])
UPLOAD_DIR = "files/education"
os.makedirs(UPLOAD_DIR, exist_ok=True)


@router.get("/", response_model=list[UserEducationOut])
def route_get_all(db: Session = Depends(get_db)):
    items = get_all_educations(db)

    for item in items:
        item["education_document"] = make_download_url(item.get("education_document"))

    return items

@router.get("/user/{user_id}", response_model=list[UserEducationOut])
def route_get_by_user(user_id: int, db: Session = Depends(get_db)):
    items = get_educations_by_user_id(db, user_id)

    for item in items:
        item["education_document"] = make_download_url(item.get("education_document"))

    return items

import urllib.parse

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
@router.post("/", response_model=UserEducationOut)
def route_create(
    user_id: int = Form(...),                     # REQUIRED
    qualification: str | None = Form(None),       # OPTIONAL
    year_of_completion: str | None = Form(None),  # Comes as STRING, even if empty
    document: UploadFile | str | None = File(None),
    db: Session = Depends(get_db),
):

    # ================================
    # SANITIZE EMPTY FORM FIELDS
    # ================================
    if qualification == "":
        qualification = None

    if year_of_completion == "" or year_of_completion is None:
        year_of_completion = None
    else:
        year_of_completion = int(year_of_completion)

    # File fix: if frontend sends "", treat as None
    if isinstance(document, str):
        document = None

    # ================================
    # SAVE DOCUMENT IF PROVIDED
    # ================================
    file_path = None

    if document:
        ext = document.filename.split(".")[-1]
        filename = f"edu_{user_id}_{uuid.uuid4()}.{ext}"
        full_path = os.path.join(UPLOAD_DIR, filename)

        with open(full_path, "wb") as f:
            f.write(document.file.read())

        file_path = full_path

    # ================================
    # INSERT SQL
    # ================================
    sql = text("""
        INSERT INTO user_education
        (user_id, qualification, year_of_completion, education_document, created_at)
        VALUES (:user_id, :qualification, :year_of_completion, :education_document, NOW())
        RETURNING *;
    """)

    result = db.execute(sql, {
        "user_id": user_id,
        "qualification": qualification,
        "year_of_completion": year_of_completion,
        "education_document": file_path,
    })

    db.commit()
    return result.fetchone()





# education router - put endpoint
@router.put("/{education_id}", response_model=UserEducationOut)
async def update_education_record(
    education_id: int,
    user_id: int = Form(...),
    qualification: str | None = Form(None),
    year_of_completion: str | None = Form(None),
    document: UploadFile | str | None = File(None),
    background_tasks: BackgroundTasks=None,
    db: Session = Depends(get_db),
):

    # 1) user
    user_obj = db.query(User).filter(User.user_id == user_id).first()
    if not user_obj:
        raise HTTPException(404, "User not found")
    old_status = user_obj.status
    old_comments = user_obj.comments

    # 2) education exists
    check = db.execute(
        text("SELECT * FROM user_education WHERE education_id = :id"),
        {"id": education_id}
    ).fetchone()
    if not check:
        raise HTTPException(404, "Education record not found")

    # 3) sanitize
    if qualification == "":
        qualification = None
    if year_of_completion in ("", None):
        year_of_completion = None
    else:
        year_of_completion = int(year_of_completion)
    if isinstance(document, str):
        document = None

    # 4) file upload
    file_path = check.education_document
    if document:
        ext = document.filename.split(".")[-1]
        filename = f"edu_{education_id}_{uuid.uuid4()}.{ext}"
        full_path = os.path.join(UPLOAD_DIR, filename)
        with open(full_path, "wb") as f:
            f.write(document.file.read())
        file_path = full_path

    # 5) update education table
    sql = text("""
        UPDATE user_education
        SET 
            user_id = :user_id,
            qualification = COALESCE(:qualification, qualification),
            year_of_completion = COALESCE(:year_of_completion, year_of_completion),
            education_document = :education_document
        WHERE education_id = :id
        RETURNING *;
    """)
    result = db.execute(sql, {
        "id": education_id,
        "user_id": user_id,
        "qualification": qualification,
        "year_of_completion": year_of_completion,
        "education_document": file_path,
    })
    db.commit()
    updated_record = result.fetchone()

    # 6) update User.status so HR can review
    new_status = "Pending Approval Education"
    db.query(User).filter(User.user_id == user_id).update({
        User.status: new_status,
        User.comments: None,
        User.modified_by: None
    })
    db.commit()

    # 7) call notification handler
    await handle_employee_update_notifications(
        db=db,
        old_status=old_status,
        new_status=new_status,
        old_comments=old_comments,
        new_comments=None,
        employee_username=user_obj.username,
        changed_sections=["Education"],
        bg=background_tasks
    )

    return updated_record




