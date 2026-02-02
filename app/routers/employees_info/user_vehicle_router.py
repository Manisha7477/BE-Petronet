from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, UploadFile, File, Form
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime, date
import os
import shutil

from app.crud.employees_info.employee_notifications_crud import handle_employee_update_notifications
from app.database import get_db
from app.models.UserModel import User
from app.schemas.employees_info.user_vehicle_schemas import (
    UserVehicleResponse,
    UserVehicleHistoryResponse
)
from app.crud.employees_info.user_vehicle_curd import (
    create_user_vehicle,
    get_user_vehicle_by_id,
    get_user_vehicles,
    update_user_vehicle,
    delete_user_vehicle,
    get_vehicle_history
)
from app.schemas.employees_info.user_vehicle_schemas import (
    UserVehicleCreate,
    UserVehicleUpdate
)

router = APIRouter(
    prefix="/user-vehicle",
    tags=["User Vehicle"]
)

UPLOAD_DIR = "files/user_vehicle"
os.makedirs(UPLOAD_DIR, exist_ok=True)

# =========================================================
# CREATE (MULTIPLE DOCUMENT UPLOAD)
# =========================================================
@router.post("/create", response_model=UserVehicleResponse)
async def create_vehicle(
    user_id: int = Form(...),
    vehicle_type: Optional[str] = Form(None),
    vehicle_make: Optional[str] = Form(None),
    vehicle_model: Optional[str] = Form(None),
    color: Optional[str] = Form(None),
    fuel_type: Optional[str] = Form(None),
    vehicle_registration_no: Optional[str] = Form(None),
    rc_expiry_date: Optional[date] = Form(None),
    insurance_provider: Optional[str] = Form(None),
    insurance_policy_number: Optional[str] = Form(None),
    insurance_expiry_date: Optional[date] = Form(None),
    puc_expiry_date: Optional[date] = Form(None),
    status:Optional[str]=Form(None),
    document_upload: List[UploadFile] = File(None),
    db: Session = Depends(get_db)
):
    # ---------- SAVE MULTIPLE FILES ----------
    file_paths = []
    if document_upload:
        for file in document_upload:
            if file.filename:
                path = os.path.join(
                    UPLOAD_DIR,
                    f"{datetime.utcnow().timestamp()}_{file.filename}"
                )
                with open(path, "wb") as f:
                    shutil.copyfileobj(file.file, f)
                file_paths.append(path)

    payload = UserVehicleCreate(
        user_id=user_id,
        vehicle_type=vehicle_type,
        vehicle_make=vehicle_make,
        vehicle_model=vehicle_model,
        color=color,
        fuel_type=fuel_type,
        rc_expiry_date=rc_expiry_date,
        insurance_provider=insurance_provider,
        vehicle_registration_no=vehicle_registration_no,
        insurance_policy_number=insurance_policy_number,
        insurance_expiry_date=insurance_expiry_date,
        puc_expiry_date=puc_expiry_date,
        status=status,
        document_upload=",".join(file_paths) if file_paths else None
    )

    return create_user_vehicle(db, payload)


# =========================================================
# UPDATE (MULTIPLE DOCUMENT UPLOAD)
# =========================================================
@router.put("/update/{vehicle_id}", response_model=UserVehicleResponse)
async def update_vehicle(
    vehicle_id: int,
    user_id: int = Form(...),
    vehicle_type: Optional[str] = Form(None),
    vehicle_make: Optional[str] = Form(None),
    vehicle_model: Optional[str] = Form(None),
    color: Optional[str] = Form(None),
    fuel_type: Optional[str] = Form(None),
    vehicle_registration_no: Optional[str] = Form(None),
    rc_expiry_date: Optional[date] = Form(None),
    insurance_provider: Optional[str] = Form(None),
    insurance_policy_number: Optional[str] = Form(None),
    insurance_expiry_date: Optional[date] = Form(None),
    puc_expiry_date: Optional[date] = Form(None),
    status:Optional[str]=Form(None),
    document_upload: List[UploadFile] = File(None),
    background_tasks: BackgroundTasks=None,
    db: Session = Depends(get_db)
):
    # 1️⃣ User
    user_obj = db.query(User).filter(User.user_id == user_id).first()
    if not user_obj:
        raise HTTPException(404, "User not found")

    old_status = user_obj.status
    old_comments = user_obj.comments

    # 2️⃣ File upload
    file_paths = []
    if document_upload:
        for file in document_upload:
            if file.filename:
                path = os.path.join(
                    UPLOAD_DIR,
                    f"{datetime.utcnow().timestamp()}_{file.filename}"
                )
                with open(path, "wb") as f:
                    shutil.copyfileobj(file.file, f)
                file_paths.append(path)

    # 3️⃣ Update vehicle
    payload = UserVehicleUpdate(
        vehicle_type=vehicle_type,
        vehicle_make=vehicle_make,
        vehicle_model=vehicle_model,
        color=color,
        fuel_type=fuel_type,
        rc_expiry_date=rc_expiry_date,
        insurance_provider=insurance_provider,
        vehicle_registration_no=vehicle_registration_no,
        insurance_policy_number=insurance_policy_number,
        insurance_expiry_date=insurance_expiry_date,
        puc_expiry_date=puc_expiry_date,
        status=status,
        document_upload=",".join(file_paths) if file_paths else None
    )

    vehicle = update_user_vehicle(db, vehicle_id, payload)
    if not vehicle:
        raise HTTPException(status_code=404, detail="Vehicle not found")

    # 4️⃣ Update user status
    new_status = "Pending Approval Vehicle"
    db.query(User).filter(User.user_id == user_id).update({
        User.status: new_status,
        User.comments: None,
        User.modified_by: None
    })
    db.commit()

    # 5️⃣ Notifications
    await handle_employee_update_notifications(
        db=db,
        old_status=old_status,
        new_status=new_status,
        old_comments=old_comments,
        new_comments=None,
        employee_username=user_obj.username,
        changed_sections=["Vehicle"],
        bg=background_tasks
    )

    return vehicle







# =========================================================
# READ
# =========================================================
@router.get("/user/{user_id}", response_model=List[UserVehicleResponse])
def list_user_vehicles(
    user_id: int,
    db: Session = Depends(get_db)
):
    return get_user_vehicles(db, user_id)





# =========================================================
# DELETE
# =========================================================
@router.delete("/delete/{vehicle_id}")
def remove_vehicle(
    vehicle_id: int,
    db: Session = Depends(get_db)
):
    success = delete_user_vehicle(db, vehicle_id)
    if not success:
        raise HTTPException(status_code=404, detail="Vehicle not found")
    return {"message": "Vehicle deleted successfully"}


@router.get(
    "/{vehicle_id}",
    response_model=UserVehicleResponse
)
def get_vehicle_by_id(
    vehicle_id: int,
    db: Session = Depends(get_db)
):
    vehicle = get_user_vehicle_by_id(db, vehicle_id)
 
    if not vehicle:
        raise HTTPException(
            status_code=404,
            detail="Vehicle not found"
        )
 
    return vehicle