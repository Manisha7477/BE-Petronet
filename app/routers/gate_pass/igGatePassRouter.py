import json
import os
import shutil
from typing import Literal, Optional
from click import File
from typing import Optional, Union
from fastapi import (
    APIRouter, Depends, UploadFile, File as FastAPIFile, Form, HTTPException
)
from fastapi import APIRouter, Depends, Form, HTTPException, HTTPException, Query, UploadFile
from sqlalchemy import text
from sqlalchemy.orm import Session
from app.crud.gate_pass.igGatePassCrud import   create_inward_gate_pass_crud, get_all_inward_gate_passes, get_cardData_crud,  get_gatepass_by_formtype, get_inward_gate_pass_by_id, update_inward_gate_pass_full
from app.database import get_db
from app.dependencies.geofence import geo_fence_dependency
from app.schemas.gate_pass.GatePass import AllGatePassListResponse,  InwardGatePassData, InwardGatePassUpdate
from app.utils.UserAuthUtils import verify_access_token  # check token

router = APIRouter(prefix="/api/GatePass/IG", 
                    # dependencies=[Depends(geo_fence_dependency)],
                      tags=["IG GatePass"])
UPLOAD_ROOT = "files/gate_pass"
os.makedirs(UPLOAD_ROOT, exist_ok=True)
 


import urllib.parse
import urllib.parse


def make_download_url(path: str) -> str:
    if not path:
        return None

    base_url = os.getenv("BackEndPath")

    # Normalize slashes
    file_path = path.replace("\\", "/")

    # Remove Windows drive letter (D:, C:, etc.)
    if ":" in file_path:
        file_path = file_path.split(":", 1)[1]

    # Remove "/Petronet" if it exists
    if file_path.startswith("/Petronet"):
        file_path = file_path.replace("/Petronet", "", 1)

    # Ensure the path starts with a single slash
    file_path = "/" + file_path.lstrip("/")

    # Encode spaces, parentheses, special characters
    encoded_path = urllib.parse.quote(file_path)

    return f"{base_url}{encoded_path}"


@router.get("/IGgetby_id/{inward_id}")
def get_by_id(inward_id: int, db: Session = Depends(get_db)):
    result = get_inward_gate_pass_by_id(db, inward_id)
    if not result:
        raise HTTPException(status_code=404, detail="Gate pass not found")

    # ---- Extract nested data safely ----
    inward_data = result.get("get_inward_gate_pass_by_id", {})

    materials = inward_data.get("materials", [])
    photos = inward_data.get("photos", [])

    # ---- Convert materials goods_photo ----
    for m in materials:
        if m.get("goods_photo"):
            m["goods_photo"] = make_download_url(m["goods_photo"])

    # ---- Convert photos inside 'photos' list ----
    for p in photos:
        for key in [
            "vehicle_photo",
            "delivery_personnel_photo",
            "delivery_personnel_id_photo",
            "goods_photo",
        ]:
            if p.get(key):
                p[key] = make_download_url(p[key])

    return result


@router.get("/IGgetall/{user_id}")
def get_all(user_id: int, db: Session = Depends(get_db)):
    result = get_all_inward_gate_passes(db, user_id)
    if not result:
        raise HTTPException(status_code=404, detail="No records found")
    return result



from fastapi import UploadFile, File

@router.post("/IGgetcreate", summary="Create Inward Gate Pass (No Materials)")
async def create_inward_gate_pass_pg(
    data: str = Form(...),
    vehicle_photo: Union[UploadFile, str, None] = File(None),
    delivery_personnel_photo: Union[UploadFile, str, None] = File(None),
    delivery_personnel_id_photo: Union[UploadFile, str, None] = File(None),
    goods_photo: Union[UploadFile, str, None] = File(None),
    db: Session = Depends(get_db),
):
    try:
        inward_json = json.loads(data)
        inward_data = InwardGatePassData(**inward_json).dict()
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Invalid JSON format: {str(e)}")

    def save_file(file_obj: UploadFile | None):
        if not file_obj:
            return None
        file_path = os.path.join(UPLOAD_ROOT, file_obj.filename)
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file_obj.file, buffer)
        return os.path.abspath(file_path).replace("\\", "/")

    file_paths = {
        "vehicle_photo": save_file(vehicle_photo),
        "delivery_personnel_photo": save_file(delivery_personnel_photo),
        "delivery_personnel_id_photo": save_file(delivery_personnel_id_photo),
        "goods_photo": save_file(goods_photo),
    }

    try:
        inward_id = create_inward_gate_pass_crud(db, inward_data, file_paths)
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Database error: {str(e)}")

    return {
        "status": "success",
        "message": "Inward Gate Pass created successfully",
        "inward_id": inward_id,
    }




@router.put("/{inward_id}", summary="Update Inward Gate Pass")
async def update_inward(
    inward_id: int,
    data: str = Form(...),
    vehicle_photo: Union[UploadFile, str, None] = File(None),
    delivery_personnel_photo: Union[UploadFile, str, None] = File(None),
    delivery_personnel_id_photo: Union[UploadFile, str, None] = File(None),
    goods_photo: Union[UploadFile, str, None] = File(None),
    db: Session = Depends(get_db)
):
    try:
        update_json = json.loads(data)
    except:
        raise HTTPException(status_code=400, detail="Invalid JSON input")

    def save(file):
        if file:
            path = os.path.join(UPLOAD_ROOT, file.filename)
            with open(path, "wb") as buffer:
                shutil.copyfileobj(file.file, buffer)
            return path.replace("\\", "/")
        return None

    # Add updated file paths if provided
    if vehicle_photo: update_json["vehicle_photo"] = save(vehicle_photo)
    if delivery_personnel_photo: update_json["delivery_personnel_photo"] = save(delivery_personnel_photo)
    if delivery_personnel_id_photo: update_json["delivery_personnel_id_photo"] = save(delivery_personnel_id_photo)
    if goods_photo: update_json["goods_photo"] = save(goods_photo)

    update_model = InwardGatePassUpdate(**update_json)

    result = update_inward_gate_pass_full(db, inward_id, update_model)

    return result
