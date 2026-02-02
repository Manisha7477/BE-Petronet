import asyncio
from decimal import Decimal
from fastapi import APIRouter, BackgroundTasks, Body, Depends, Query, HTTPException
from pydantic import BaseModel
from sqlalchemy import text
from sqlalchemy.orm import Session
from typing import List
from app.crud.leave.analytics_crud import create_leave_balance, delete_leave_balance, get_all_leave_balances, get_leave_balance_by_id, update_leave_balance
from app.crud.leave.leave_notifications_crud import handle_supervisor_action
from app.database import get_db
from app.schemas.leave.analytics_shema import HRStationLeaveCount, HRStationLeaveCountResponse, LeaveBalanceCreate, LeaveBalanceResponse, LeaveBalanceUpdate, SupervisorLeaveCount, SupervisorLeaveCountResponse,  UpdateLeaveApplicationSupervisorResponse
 
router = APIRouter(
    prefix="/api/leave",
    tags=["Leave Analytics and Allocatons"]
)
 
@router.get("/hr-station-leave-count", response_model=HRStationLeaveCountResponse)
def get_hr_station_leave_count(db: Session = Depends(get_db)):
    """
    Get total approved leaves for all stations with percentage split and monthly trends.
    """
    query = text("""
        SELECT public.get_hr_station_leave_count() AS result;
    """)
 
    row = db.execute(query).fetchone()
 
    if not row or not row[0]:
        raise HTTPException(status_code=404, detail="No leave data found")
 
    # The function returns a JSON object; row[0] is already a Python dict
    return row[0]


@router.get("/supervisor-leave-count", response_model=SupervisorLeaveCountResponse)
def get_supervisor_leave_count_route(
    supervisor_id: int = Query(..., description="Supervisor ID"),
    db: Session = Depends(get_db)
):
    query = text("""
        SELECT public.get_supervisor_leave_count(:supervisor_id_param) AS result;
    """)
 
    row = db.execute(query, {"supervisor_id_param": supervisor_id}).fetchone()
 
    if not row or not row[0]:
        raise HTTPException(status_code=404, detail="No data found for this supervisor")
 
    # row[0] is already a Python dict, no need to json.loads()
    return row[0]


 
@router.get("/getaAllLeave", response_model=list[LeaveBalanceResponse])
def fetch_all(db: Session = Depends(get_db)):
    return get_all_leave_balances(db)
 
@router.get("/get_all_allocation")
def get_all_user_leave_balance(db: Session = Depends(get_db)):
    """
    Returns leave balance for ALL users grouped by readable leave type names.
    EL_E and EL_NE are clubbed and returned as 'Earned Leave'.
    """

    query = text("""
        SELECT
            lb.balance_id,
            lb.user_id,

            u.first_name,
            u.last_name,

            u.grade AS grade_name,
            st.station_name,

            lb.type_id,
            lt.code AS leave_code,
            lt.name AS leave_type_name,

            lb.allocated,
            lb.used,
            lb.balance,
            lb.is_usable,
            lb.created_date

        FROM leave_balances lb

        LEFT JOIN users u
            ON u.user_id = lb.user_id

        LEFT JOIN station st
            ON st.station_id = u.station_id

        LEFT JOIN leave_types lt
            ON lt.type_id = lb.type_id

        ORDER BY lb.user_id, lb.type_id;
    """)

    rows = db.execute(query).mappings().all()

    if not rows:
        raise HTTPException(status_code=404, detail="No leave balance data found")

    users_map = {}

    for row in rows:
        uid = row["user_id"]

        if uid not in users_map:
            users_map[uid] = {
                "user_id": uid,
                "username": f"{row['first_name']} {row['last_name']}".strip(),
                "grade_name": row["grade_name"],
                "station_name": row["station_name"],
                "leave_types": {}
            }

        # ---- CLUB EARNED LEAVE TYPES ----
        if row["leave_code"] in ("EL_E", "EL_NE"):
            leave_type_key = "Earned Leave"
        else:
            leave_type_key = row["leave_type_name"] or f"type_{row['type_id']}"

        leave_types = users_map[uid]["leave_types"]

        # ---- MERGE LOGIC ----
        if leave_type_key not in leave_types:
            leave_types[leave_type_key] = {
                "allocated": row["allocated"] or 0,
                "used": row["used"] or 0,
                "balance": row["balance"] or 0,
                "is_usable": row["is_usable"],
                "created_date": row["created_date"]
            }
        else:
            leave_types[leave_type_key]["allocated"] += row["allocated"] or 0
            leave_types[leave_type_key]["used"] += row["used"] or 0
            leave_types[leave_type_key]["balance"] += row["balance"] or 0

    return list(users_map.values())


# -----------------------------
# GET SUPERVISOR LEAVE COUNT
# -----------------------------
import logging
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import text
from datetime import date, datetime
from typing import List, Optional

logger = logging.getLogger("leave_application_debug")
logger.setLevel(logging.DEBUG)

class UpdateLeaveApplicationSupervisorRequest(BaseModel):
    leave_id: Optional[int] = None
    user_id: Optional[int] = None
    user_name: Optional[str] = None
    supervisor_id: Optional[int] = None
    supervisor_name: Optional[str] = None

    leave_type: Optional[str] = None
    from_date: Optional[date] = None
    to_date: Optional[date] = None
    number_of_days: Optional[Decimal] = None
    reason: Optional[str] = None

    document_path: Optional[str] = None
    contact_address: Optional[str] = None
    phone_number: Optional[str] = None

    reversal_from_date: Optional[date] = None
    reversal_to_date: Optional[date] = None
    reversal_remarks: Optional[str] = None
    leave_nature: Optional[str] = None

    status: Optional[str] = None
    comment: Optional[str] = None
    supervisor_remarks: Optional[str] = None

@router.put(
    "/update-leave-application-supervisor",
    response_model=List[UpdateLeaveApplicationSupervisorResponse]
)
def update_leave_application_supervisor(
    payload: UpdateLeaveApplicationSupervisorRequest = Body(...),
    background_tasks: BackgroundTasks = BackgroundTasks(),
    db: Session = Depends(get_db),
):
    query = text("""
        UPDATE hr_leave_application
        SET
            user_id = COALESCE(:user_id, user_id),
            user_name = COALESCE(:user_name, user_name),
            supervisor_id = COALESCE(:supervisor_id, supervisor_id),
            supervisor_name = COALESCE(:supervisor_name, supervisor_name),
            leave_type = COALESCE(:leave_type, leave_type),
            from_date = COALESCE(:from_date, from_date),
            to_date = COALESCE(:to_date, to_date),
            number_of_days = COALESCE(:number_of_days, number_of_days),
            reason = COALESCE(:reason, reason),
            document_path = COALESCE(:document_path, document_path),
            contact_address = COALESCE(:contact_address, contact_address),
            phone_number = COALESCE(:phone_number, phone_number),
            reversal_from_date = COALESCE(:reversal_from_date, reversal_from_date),
            reversal_to_date = COALESCE(:reversal_to_date, reversal_to_date),
            reversal_remarks = COALESCE(:reversal_remarks, reversal_remarks),
            status = COALESCE(:status, status),
                 leave_nature= COALESCE(:leave_nature, leave_nature),
            supervisor_remarks = COALESCE(:supervisor_remarks, supervisor_remarks),
            updated_at = now()
        WHERE leave_id = :leave_id
        RETURNING *;
    """)

    # ✅ params must be plain Python values
    params = payload.dict()

    if not params.get("leave_id"):
        raise HTTPException(status_code=400, detail="leave_id is required")

    result = db.execute(query, params)
    db.commit()

    row = result.mappings().first()
    if not row:
        raise HTTPException(status_code=404, detail="Leave application not found")

    background_tasks.add_task(
        handle_supervisor_action,
        db,
        row,
        background_tasks
    )

    return [row]
