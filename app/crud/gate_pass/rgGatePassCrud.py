import datetime
import json
import os
from typing import Any
from fastapi import UploadFile
from sqlalchemy.orm import Session
from sqlalchemy import text

from app.schemas.gate_pass.GatePass import  APIResponse, OutwardGatePassByUserRequest, ReturnableGatePassData, UpdateReturnableGatePassRequest

def update_returnable_gate_pass_by_outward_id(
    db: Session,
    outward_id: int,
    payload: UpdateReturnableGatePassRequest
) -> APIResponse:
 
    # Updated SQL call (ONLY 5 parameters now)
    sql = text("""
        SELECT * FROM fn_update_returnable_gate_pass_by_outward_id(
            :p_outward_id,
            :p_returnable_gate_pass_no,
            :p_approved_by,
            :p_status,
            :p_updated_by
        );
    """)
 
    # Execute the function synchronously
    result = db.execute(sql, {
        "p_outward_id": outward_id,
        "p_returnable_gate_pass_no": payload.returnable_gate_pass_no,
        "p_approved_by": payload.approved_by,
        "p_status": payload.status,
        "p_updated_by": payload.updated_by
    })
 
    row = result.fetchone()
 
    if row is None:
        return APIResponse(
            status_code=500,
            status_message="Unexpected error. No result returned.",
            data=None
        )
 
    updated_id = row[0]
    status_code = row[1]
    status_message_text = row[3]
 
    if status_code == 404:
        return APIResponse(
            status_code=status_code,
            status_message=status_message_text,
            data=None
        )
 
    # Commit changes to persist DB updates
    db.commit()
 
    # Fetch full updated row from master table
    fetch_sql = text("""
        SELECT * FROM returnable_gate_pass
        WHERE outward_id = :outward_id;
    """)
 
    full_row = db.execute(fetch_sql, {"outward_id": outward_id}).fetchone()
 
    data = ReturnableGatePassData(
        returnable_id=full_row.returnable_id,
        outward_id=full_row.outward_id,
        returnable_gate_pass_no=full_row.returnable_gate_pass_no,
        approved_by=full_row.approved_by,
        date_time=full_row.date_time,
        status=full_row.status,
        created_by=full_row.created_by,
        updated_by=full_row.updated_by,
        created_at=full_row.created_at,
        updated_at=full_row.updated_at
    )
 
    return APIResponse(
        status_code=status_code,
        status_message=status_message_text,
        data=data
    )



def insert_returnable_materials_and_photos(
    db: Session,
    gate_pass_no: str,
    materials: list,
    vehicle_photo: str,
    delivery_personnel_photo: str,
    delivery_personnel_id_photo: str,
    goods_photo: str,
    uploaded_by: str
):
    """
    Calls the PostgreSQL function insert_returnable_materials_and_photos.
    JSON casting handled entirely in Python using json.dumps().
    """

    query = text("""
        SELECT public.insert_returnable_materials_and_photos(
            :p_gate_pass_no,
            :p_materials,
            :p_vehicle_photo,
            :p_delivery_personnel_photo,
            :p_delivery_personnel_id_photo,
            :p_goods_photo,
            :p_uploaded_by
        ) AS result;
    """)

    try:
        # Convert Python list of dicts to JSON string for PostgreSQL
        result = db.execute(
            query,
            {
                "p_gate_pass_no": gate_pass_no,
                "p_materials": json.dumps(materials),  # JSON string
                "p_vehicle_photo": vehicle_photo,
                "p_delivery_personnel_photo": delivery_personnel_photo,
                "p_delivery_personnel_id_photo": delivery_personnel_id_photo,
                "p_goods_photo": goods_photo,
                "p_uploaded_by": uploaded_by
            }
        ).fetchone()

        db.commit()
        return result[0] if result else {"status": "error", "message": "No response from function"}

    except Exception as e:
        db.rollback()
        raise Exception(f"Database error: {str(e)}")

def get_outward_gate_pass_by_user_crud(db: Session, req: OutwardGatePassByUserRequest):
    """
    Calls the PostgreSQL function:
    public.get_outward_gate_pass_by_station(p_user_id bigint)
    """
    try:
        sql = text("""
            SELECT public.get_outward_gate_pass_by_station(:p_user_id)
        """)
        result = db.execute(sql, {"p_user_id": req.user_id}).scalar_one_or_none()

        if result is None:
            return {
                "status_code": 404,
                "status_message": "No records found for this user/station.",
                "data": []
            }

        return result  # Already a JSON response

    except Exception as e:
        db.rollback()
        return {
            "status_code": 500,
            "status_message": f"Database error: {str(e)}",
            "data": []
        }

def create_returnable_gate_pass_from_outward_crud(db, outward_id: int, created_by: str, approver_name: str):
        """
        Calls stored procedure: create_returnable_gate_pass_from_outward
        and returns the JSON result from PostgreSQL.
        """

        sql = text("""
            SELECT public.create_returnable_gate_pass_from_outward(
                :p_outward_id,
                :p_created_by,
                :p_approver_name
            ) AS result;
        """)

        result = db.execute(sql, {
            "p_outward_id": outward_id,
            "p_created_by": created_by,
            "p_approver_name": approver_name
        }).scalar()

        db.commit()

        # Function returns JSONB → convert to Python dict
        if isinstance(result, str):
            import json
            result = json.loads(result)

        return result
 


def track_returnable_gate_pass_crud(db: Session, outward_id: int, action: str = None):
        """
        Track a returnable gate pass and optionally approve it.
        Ensures station_id is included in the returned JSON, even for existing GPs.
 
        :param db: SQLAlchemy session
        :param outward_id: ID of the outward gate pass
        :param action: Optional action, e.g., 'approve' to change status from pending → returnable
        :return: JSON response from PostgreSQL function including station_id
        """
        try:
            # Step 1: Fetch created_by & approver_name from outward_gate_pass
            fetch_query = text("""
                SELECT created_by, approver_name
                FROM outward_gate_pass
                WHERE outward_id = :oid
            """)
            record = db.execute(fetch_query, {"oid": outward_id}).fetchone()
 
            if not record:
                return {"status": "error", "message": "Invalid outward_id"}
 
            created_by = record[0]
            approver_name = record[1]
 
            # Step 2: Convert approver_name → user_id
            approver_user_id = None
            if approver_name:
                user_query = text("""
                    SELECT user_id
                    FROM users
                    WHERE TRIM(LOWER(first_name) || ' ' || LOWER(last_name)) = TRIM(LOWER(:name))
                    LIMIT 1
                """)
                user_rec = db.execute(user_query, {"name": approver_name}).fetchone()
                approver_user_id = user_rec[0] if user_rec else None
 
            # Step 3: Call PostgreSQL function with optional action
            call_query = text("""
                SELECT public.returnable_gate_pass_tracker(
                    :p_outward_id,
                    :p_created_by,
                    :p_approver_id,
                    :p_action
                ) AS result;
            """)
 
            result = db.execute(
                call_query,
                {
                    "p_outward_id": outward_id,
                    "p_created_by": created_by,
                    "p_approver_id": approver_user_id,
                    "p_action": action
                }
            ).fetchone()
 
            db.commit()
 
            # Parse raw JSON
            raw = result[0]
            if isinstance(raw, str):
                data = json.loads(raw)
            else:
                data = raw
 
            # Step 4: Ensure station_id is added for existing returnable GP
            if "data" in data:
                if "station_id" not in data["data"] or data["data"]["station_id"] is None:
                    approved_by_id = data["data"].get("approver_user_id")
                    if approved_by_id:
                        station_query = text("""
                            SELECT station_id
                            FROM users
                            WHERE user_id = :uid
                        """)
                        station_rec = db.execute(station_query, {"uid": approved_by_id}).fetchone()
                        if station_rec:
                            data["data"]["station_id"] = station_rec[0]
 
            return data
 
        except Exception as e:
            db.rollback()
            raise Exception(f"Database error: {str(e)}")
        



def rg_get_by_station(db: Session, user_id: int) -> Any:
        result = db.execute(
            text("""
                SELECT public.get_returnable_gate_pass_by_station(:user_id) AS result;
            """),
            {"user_id": user_id}
        ).fetchone()

        if result and result[0]:
            return result[0]  # JSON returned from PostgreSQL

        return {
            "status_code": 500,
            "status_message": "Unexpected error: No data returned",
            "data": [],
            "security": []
        }