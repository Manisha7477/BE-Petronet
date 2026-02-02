import datetime
import json
import os
from fastapi import HTTPException, UploadFile
from sqlalchemy.orm import Session
from sqlalchemy import text

from app.schemas.gate_pass.GatePass import InwardMaterialDetailsRequest, OutwardGatePassByUserRequest
BASE_URL = os.getenv("BackEndPath")

def create_outward_gate_pass(db, payload):
    try:
        sql = text("""
            SELECT create_outward_gate_pass_with_photos(
                :station,
                :issuing_authority,
                :department_contractor_name,
                :purpose,
                :address,
                :material_taken_by,
                :vehicle_no,
                :driver_phone,
                :initiator_name,
                :approver_name,
                :approver_id,
                :created_by,
                :vehicle_photo,
                :delivery_personnel_photo,
                :delivery_personnel_id_photo,
                :goods_photo,
                :status
            )
        """)

        row = db.execute(sql, {
            "station": payload.station,
            "issuing_authority": payload.issuing_authority,
            "department_contractor_name": payload.department_contractor_name,
            "purpose": payload.purpose,
            "address": payload.address,
            "material_taken_by": payload.material_taken_by,
            "vehicle_no": payload.vehicle_no,
            "driver_phone": payload.driver_phone,
            "initiator_name": payload.initiator_name,
            "approver_name": payload.approver_name,
            "approver_id": payload.approver_id,     # <-- correct position
            "created_by": payload.created_by,
            "vehicle_photo": payload.vehicle_photo,
            "delivery_personnel_photo": payload.delivery_personnel_photo,
            "delivery_personnel_id_photo": payload.delivery_personnel_id_photo,
            "goods_photo": payload.goods_photo,
            "status": payload.status,
        }).fetchone()

        if row is None:
            raise HTTPException(status_code=500, detail="No response from DB function")

        db.commit()
        result_json = row[0]
        return json.loads(result_json) if isinstance(result_json, str) else result_json

    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))


def update_outward_gate_pass(db, outward_id: int, payload, file_paths=None):
    """Update Outward Gate Pass text + photos"""

    try:
        sql = text("""
            SELECT update_outward_gate_pass(
                :approver_id,
                :outward_id,
                :purpose,
                :vehicle_no,
                :driver_phone,
                :updated_by,
                :vehicle_photo,
                :delivery_personnel_photo,
                :delivery_personnel_id_photo,
                :goods_photo,
                :status
            )
        """)

        params = {
            "approver_id":  payload.approver_id,
            "outward_id": outward_id,
            "purpose": payload.purpose,
            "vehicle_no": payload.vehicle_no,
            "driver_phone": payload.driver_phone,
            "updated_by": payload.updated_by,
            "vehicle_photo": file_paths.get("vehicle_photo") if file_paths else None,
            "delivery_personnel_photo": file_paths.get("delivery_personnel_photo") if file_paths else None,
            "delivery_personnel_id_photo": file_paths.get("delivery_personnel_id_photo") if file_paths else None,
            "goods_photo": file_paths.get("goods_photo") if file_paths else None,
            "status": payload.status,
        }

        row = db.execute(sql, params).fetchone()

        if not row:
            raise HTTPException(status_code=404, detail="No record found")

        db.commit()

        result = row[0]
        return json.loads(result) if isinstance(result, str) else result

    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))

def get_outward_gate_pass_by_user_crud(db: Session, user_id: int):

    try:
        sql = text("""
            SELECT public.get_outward_gate_pass_by_station(:p_user_id)
        """)

        # Use user_id directly
        result = db.execute(sql, {"p_user_id": user_id}).scalar_one_or_none()

        if result is None:
            return {
                "status_code": 404,
                "status_message": "No records found for this user/station.",
                "data": []
            }

        return result  # PostgreSQL function already returns JSON

    except Exception as e:
        db.rollback()
        return {
            "status_code": 500,
            "status_message": f"Database error: {str(e)}",
            "data": []
        }


def get_outward_gate_pass_by_id(db, outward_id: int):
    try:
        sql = text("SELECT get_outward_gate_pass_by_id(:outward_id)")
        row = db.execute(sql, {"outward_id": outward_id}).fetchone()
 
        if row is None:
            raise HTTPException(status_code=500, detail="No response from DB function")
 
        result_json = row[0]
        result = json.loads(result_json) if isinstance(result_json, str) else result_json
        return result
 
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
 