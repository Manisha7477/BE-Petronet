from datetime import datetime
import json
import os
import shutil
from typing import Any
from click import File
from fastapi import (
    APIRouter, BackgroundTasks, Depends, UploadFile, File as FastAPIFile, Form, HTTPException
)
from fastapi import APIRouter, Depends, Form, HTTPException, HTTPException, Query, UploadFile
from sqlalchemy import text
from sqlalchemy.orm import Session
from app.crud.gate_pass.rgGatePassCrud import create_returnable_gate_pass_from_outward_crud, insert_returnable_materials_and_photos, rg_get_by_station, track_returnable_gate_pass_crud, update_returnable_gate_pass_by_outward_id
from app.database import get_db
from app.schemas.gate_pass.GatePass import ReturnableGatePassRequest, ReturnableGatePassResponse, ReturnableGatePassResponses, UpdateReturnableGatePassRequest 
from app.utils.UserAuthUtils import verify_access_token  # check token

router = APIRouter(prefix="/api/GatePassRG", tags=["RG GatePass"])
UPLOAD_ROOT = "files/gate_pass"
os.makedirs(UPLOAD_ROOT, exist_ok=True)

@router.put("/UpdateReturnableGatePass", summary="Update Returnable Gate Pass")
def update_returnable_gate_pass(
    request: UpdateReturnableGatePassRequest,
    db: Session = Depends(get_db),  # sync session
    background_tasks: BackgroundTasks = None,
    current_user: str = Depends(verify_access_token)
):
    try:
        # Call the synchronous CRUD function (no await)
        result = update_returnable_gate_pass_by_outward_id(
            db=db,
            outward_id=request.outward_id,  # included in request body
            payload=request
        )
 
        if result.status_code != 200:
            raise HTTPException(
                status_code=result.status_code,
                detail=result.status_message
            )
 
        return {
            "status_code": result.status_code,
            "status_message": result.status_message,
            "data": result.data
        }
 
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
 

def save_upload_file(upload_file: UploadFile, folder: str) -> str:
    """Save uploaded file to disk and return its path."""
    timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
    file_ext = os.path.splitext(upload_file.filename)[1]
    filename = f"{timestamp}_{upload_file.filename}"
    file_path = os.path.join(folder, filename)
   
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(upload_file.file, buffer)
   
    return file_path
 
@router.post("/insert-return")
async def insert_returnable_materials(
    returnable_gate_pass_no: str = Form(...),
    uploaded_by: str = Form(...),
    materials: str = Form(...),  # JSON string of materials
    vehicle_photo: UploadFile = File(...),
    delivery_personnel_photo: UploadFile = File(...),
    delivery_personnel_id_photo: UploadFile = File(...),
    goods_photo: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    """
    Inserts/updates returnable materials and gate pass photos.
    """
    import json
    try:
        # Parse materials JSON string
        materials_list = json.loads(materials)
 
        # Save uploaded photos
        file_paths = {
            "vehicle_photo": save_upload_file(vehicle_photo, UPLOAD_ROOT),
            "delivery_personnel_photo": save_upload_file(delivery_personnel_photo, UPLOAD_ROOT),
            "delivery_personnel_id_photo": save_upload_file(delivery_personnel_id_photo, UPLOAD_ROOT),
            "goods_photo": save_upload_file(goods_photo, UPLOAD_ROOT),
        }
 
        # Call CRUD function
        result = insert_returnable_materials_and_photos(
            db=db,
            gate_pass_no=returnable_gate_pass_no,
            materials=materials_list,
            vehicle_photo=file_paths["vehicle_photo"],
            delivery_personnel_photo=file_paths["delivery_personnel_photo"],
            delivery_personnel_id_photo=file_paths["delivery_personnel_id_photo"],
            goods_photo=file_paths["goods_photo"],
            uploaded_by=uploaded_by
        )
 
        return {"success": True, "data": result}
 
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Database error: {str(e)}")

@router.get("/track", response_model=Any)
def track_returnable_gate_pass(
    outward_id: int,
    db: Session = Depends(get_db)
):
    try:
        result = track_returnable_gate_pass_crud(
            db=db,
            outward_id=outward_id
        )
        return result
 
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
 

 
@router.post("/create-from-outward", summary="Create Returnable Gate Pass from Outward")
async def create_returnable_gate_pass_from_outward(
    request: ReturnableGatePassRequest,
    db: Session = Depends(get_db),
):
    """
    Create Returnable Gate Pass from an existing Outward Gate Pass.
    """

    try:
        result = create_returnable_gate_pass_from_outward_crud(
            db,
            outward_id=request.outward_id,
            created_by=request.created_by,
            approver_name=request.approver_name,
        )
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Database error: {str(e)}")

    return {
        "status": "success",
        "message": "Returnable Gate Pass created successfully",
        "data": result
    }


@router.get("/station/{user_id}", response_model=Any)
def get_returnable_gate_pass_by_station(
    user_id: int,
    db: Session = Depends(get_db)
):
    """
    Returns returnable gate pass data for user's station.
    Station is mapped from outward_gate_pass table.
    """
    result = rg_get_by_station(db, user_id)
    return result


