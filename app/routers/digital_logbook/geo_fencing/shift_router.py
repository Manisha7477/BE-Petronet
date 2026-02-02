from datetime import time
from fastapi import Depends
from pydantic import BaseModel
from requests import Session
from sqlalchemy import text
from typing import Optional
from typing import List, Optional

from app.crud.digital_logbook.geo_fencing.verification_logic import get_all_current_shift_incharges
from app.database import get_db
from app.schemas.digital_logbook.geo_fencing.common import HandoverAcceptSchema, HandoverRequestSchema
from app.schemas.digital_logbook.geo_fencing.geo_acs_schemas import APIResponse
from app.utils.UserAuthUtils import verify_access_token
from app.utils.shift_service import accept_handover, request_handover
from fastapi import APIRouter, Depends, HTTPException, Header
from fastapi import Header, HTTPException, Depends


from fastapi import APIRouter, Depends, Header, Query, HTTPException
from app.database import get_db
router = APIRouter(tags=["Shift handover "] ,prefix="/digital")


from pydantic import BaseModel
from datetime import datetime


class CurrentShiftInchargeResponse(BaseModel):
    station_id: int
    station_name: str
    station_code: str

    shift_id: int

    user_id: int
    first_name: Optional[str]
    last_name: Optional[str]
    employee_code: Optional[str]
    designation: Optional[str]
    email: Optional[str]

    responsibility_from: datetime

    class Config:
        from_attributes = True

@router.get(
    "/current-incharge",
    response_model=List[CurrentShiftInchargeResponse],
    summary="Get current shift in-charge for all stations"
)
def get_current_shift_incharge(
    conn=Depends(get_db)
):
    return get_all_current_shift_incharges(conn)




@router.get("/my")
def get_my_location_access_approvals(
    user_id: int = Query(...),
    db=Depends(get_db)
):
    print("DEBUG: user_id =", user_id)

    query = text("""
        SELECT DISTINCT
            laa.id,
            laa.requested_station_id,
            rs.station_name AS requested_station_name,

            laa.approved_by_station_id,
            aps.station_name AS approved_station_name,

            laa.requested_by_user_id,
            ru.username AS requested_by_username,
            ru.first_name AS requested_by_first_name,
            ru.last_name AS requested_by_last_name,

            laa.approved_by_user_id,
            au.username AS approved_by_username,
            au.first_name AS approved_by_first_name,
            au.last_name AS approved_by_last_name,
              laa.status  AS status,


            laa.approved_at,
            laa.expires_at
        FROM location_access_approval laa

        JOIN users ru ON ru.user_id = laa.requested_by_user_id
        JOIN users au ON au.user_id = laa.approved_by_user_id

        JOIN station rs ON rs.station_id = laa.requested_station_id
        JOIN station aps ON aps.station_id = laa.approved_by_station_id

        WHERE laa.requested_by_user_id = :user_id
           OR laa.approved_by_user_id = :user_id

        ORDER BY laa.id DESC
    """)

    result = db.execute(query, {"user_id": user_id}).mappings().all()

    print("DEBUG: result count =", len(result))

    return {
        "count": len(result),
        "data": result
    }


@router.get("/all")
def get_all_location_access_approvals(
    db=Depends(get_db)
):
    query = text("""
        SELECT DISTINCT
            laa.id,
            laa.requested_station_id,
            rs.station_name AS requested_station_name,

            laa.approved_by_station_id,
            aps.station_name AS approved_station_name,

            laa.requested_by_user_id,
            ru.username AS requested_by_username,
            ru.first_name AS requested_by_first_name,
            ru.last_name AS requested_by_last_name,

            laa.approved_by_user_id,
            au.username AS approved_by_username,
            au.first_name AS approved_by_first_name,
            au.last_name AS approved_by_last_name,
            laa.status  AS status,

            laa.approved_at,
            laa.expires_at
        FROM location_access_approval laa

        JOIN users ru ON ru.user_id = laa.requested_by_user_id
        JOIN users au ON au.user_id = laa.approved_by_user_id

        JOIN station rs ON rs.station_id = laa.requested_station_id
        JOIN station aps ON aps.station_id = laa.approved_by_station_id

        ORDER BY laa.id DESC
    """)

    result = db.execute(query).mappings().all()

    return {
        "count": len(result),
        "data": result
    }

@router.get(
    "/pending-handover",
    summary="Get latest pending handover request for a user"
)
def get_latest_pending_handover(
    user_id: int = Query(..., description="User ID"),
    db: Session = Depends(get_db)
):
    print("\n==============================")
    print("DEBUG: get_latest_pending_handover")
    print("DEBUG: user_id =", user_id)
    print("==============================")

    query = text("""
        SELECT
            ssi.id,
            ssi.station_id,
            ssi.shift_id,

            ssi.user_id AS from_user_id,
            fu.first_name AS from_user_first_name,
            fu.last_name AS from_user_last_name,

            ssi.handover_to_user_id AS to_user_id,
            tu.first_name AS to_user_first_name,
            tu.last_name AS to_user_last_name,

            ssi.handover_requested_at,
            ssi.comment_for_next_incharge,
            ssi.created_at
        FROM station_shift_incharge ssi
        JOIN users fu ON fu.user_id = ssi.user_id
        JOIN users tu ON tu.user_id = ssi.handover_to_user_id
        WHERE ssi.handover_to_user_id = :user_id
          AND ssi.handover_accepted_at IS NULL
        ORDER BY
            ssi.handover_requested_at DESC NULLS LAST,
            ssi.created_at DESC
        LIMIT 1
    """)

    row = db.execute(query, {"user_id": user_id}).mappings().first()

    print("DEBUG: pending_handover_row =", row)

    if not row:
        return {
            "user_id": user_id,
            "has_pending_handover": False,
            "data": None
        }

    return {
        "user_id": user_id,
        "has_pending_handover": True,
        "data": {
            "handover_id": row["id"],
            "station_id": row["station_id"],
            "shift_id": row["shift_id"],

            "from_user": {
                "id": row["from_user_id"],
                "first_name": row["from_user_first_name"],
                "last_name": row["from_user_last_name"]
            },

            "to_user": {
                "id": row["to_user_id"],
                "first_name": row["to_user_first_name"],
                "last_name": row["to_user_last_name"]
            },

            "handover_requested_at": row["handover_requested_at"],
            "comment_for_next_incharge": row["comment_for_next_incharge"]
        }
    }

@router.get(
    "/digital-role",
    summary="Resolve user role + shift status in one API"
)
def resolve_user_role_and_status(
    user_id: int = Query(..., description="User ID"),
    db=Depends(get_db)
):
    print("\n==============================")
    print("DEBUG: resolve_user_role_and_status")
    print("DEBUG: user_id =", user_id)
    print("==============================")

    # --------------------------------------------------
    # 1️⃣ PENDING TAKEOVER REQUEST
    # --------------------------------------------------
    pending_row = db.execute(
        text("""
            SELECT
                id,
                station_id,
                shift_id,
                user_id AS from_user,
                handover_to_user_id
            FROM station_shift_incharge
            WHERE handover_to_user_id = :user_id
              AND handover_accepted_at IS NULL
            LIMIT 1
        """),
        {"user_id": user_id}
    ).mappings().first()

    print("DEBUG: pending_row =", pending_row)

    if pending_row:
        print("DEBUG: USER HAS PENDING TAKEOVER REQUEST")

        return {
            "user_id": user_id,
            "pending_takeover_request": True,
            "is_shift_incharge": False,
            "normal_employee": False,
            "role_id": None,
            "role_name": "Pending Shift Takeover",
            "source": "PENDING_TAKEOVER",
            "station_id": pending_row["station_id"],
            "shift_id": pending_row["shift_id"]
        }

    # --------------------------------------------------
    # 2️⃣ ACTIVE SHIFT IN-CHARGE
    # --------------------------------------------------
    shift_row = db.execute(
        text("""
            SELECT
                id,
                station_id,
                shift_id,
                user_id,
                responsibility_from
            FROM station_shift_incharge
            WHERE user_id = :user_id
              AND responsibility_to IS NULL
            LIMIT 1
        """),
        {"user_id": user_id}
    ).mappings().first()

    print("DEBUG: shift_row =", shift_row)

    if shift_row:
        print("DEBUG: USER IS ACTIVE SHIFT INCHARGE")

        return {
            "user_id": user_id,
            "pending_takeover_request": False,
            "is_shift_incharge": True,
            "normal_employee": False,
            "role_id": None,
            "role_name": "Shift Incharge",
            "source": "SHIFT_INCHARGE",
            "station_id": shift_row["station_id"],
            "shift_id": shift_row["shift_id"]
        }

    # --------------------------------------------------
    # 3️⃣ ROLE FROM ROLE PERMISSIONS (submenu_id = 1)
    # --------------------------------------------------
    role_row = db.execute(
        text("""
            SELECT DISTINCT
                r.role_id,
                r.role_name
            FROM roles r
            JOIN role_permissions rp
                ON rp.role_id = r.role_id
            WHERE rp.user_id = :user_id
              AND rp.submenu_id = 1
              AND r.is_deleted = FALSE
            LIMIT 1
        """),
        {"user_id": user_id}
    ).mappings().first()

    print("DEBUG: role_row =", role_row)

    if role_row:
        print("DEBUG: USER ROLE FOUND FROM ROLE_PERMISSIONS")

        return {
            "user_id": user_id,
            "pending_takeover_request": False,
            "is_shift_incharge": False,
            "normal_employee": False,
            "role_id": role_row["role_id"],
            "role_name": role_row["role_name"],
            "source": "ROLE_PERMISSION",
            "station_id": None,
            "shift_id": None
        }

    # --------------------------------------------------
    # 4️⃣ NORMAL EMPLOYEE (DEFAULT FALLBACK)
    # --------------------------------------------------
    print("DEBUG: USER IS NORMAL EMPLOYEE")

    return {
        "user_id": user_id,
        "pending_takeover_request": False,
        "is_shift_incharge": False,
        "normal_employee": True,
        "role_id": None,
        "role_name": "Employee",
        "source": "DEFAULT",
        "station_id": None,
        "shift_id": None
    }


@router.post(
    "/handover/request",
    response_model=APIResponse,
    summary="Request shift handover"
)
def handover_request(
    payload: HandoverRequestSchema,
    conn=Depends(get_db)
):
    request_handover(
        conn,
        payload.comment_for_next_incharge,
        payload.station_id,
        payload.shift_id,
        payload.from_user_id,
        payload.to_user_id
    )

    return {
        "status_code": 200,
        "status_message": "Handover requested successfully",
        "data": {
            "comment_for_next_incharge": payload.comment_for_next_incharge,
            "station_id": payload.station_id,
            "shift_id": payload.shift_id,
            "from_user_id": payload.from_user_id,
            "to_user_id": payload.to_user_id
        }
    }


@router.post(
    "/handover/accept",
    response_model=APIResponse,
    summary="Accept shift handover"
)
def handover_accept(
    payload: HandoverAcceptSchema,
    conn=Depends(get_db)
):
    accept_handover(
        conn,
        payload.station_id,
        payload.shift_id,
        payload.user_id
    )

    return {
        "status_code": 200,
        "status_message": "Handover accepted successfully",
        "data": {
            "station_id": payload.station_id,
            "shift_id": payload.shift_id,
            "accepted_by_user_id": payload.user_id
        }
    }



@router.get("/GetALlEngineersDD-digital")
def fetch_all_engineers(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: str = Depends(verify_access_token)
):
    from sqlalchemy.sql import text as sql_text

    try:
        query = sql_text("""
            SELECT DISTINCT
                u.user_id,
                u.username,
                u.first_name,
                u.last_name,
                u.email,
                u.contact_phone,
                r.role_name
            FROM users u
            INNER JOIN role_permissions rp ON rp.user_id = u.user_id
            INNER JOIN roles r ON r.role_id = rp.role_id
            WHERE rp.submenu_id = :submenu_id
              AND rp.role_id = :role_id
              AND u.station_id = (
                  SELECT station_id
                  FROM users
                  WHERE user_id = :current_user_id
              )
        """)

        result = db.execute(
            query,
            {
                "submenu_id": 1,
                "role_id": 1,
                "current_user_id": user_id
            }
        ).fetchall()

        data = [
            {
                "user_id": row.user_id,
                "username": row.username,
                "first_name": row.first_name,
                "last_name": row.last_name,
                "email": row.email,
                "contact_phone": row.contact_phone,
                "role_name": row.role_name
            }
            for row in result
        ]

        return {
            "statusCode": "0000",
            "statusMessage": "Success",
            "data": data
        }

    except Exception as e:
        print("ENGINEER DD ERROR:", str(e))
        raise HTTPException(
            status_code=500,
            detail={
                "statusCode": "9999",
                "statusMessage": str(e),
                "data": []
            }
        )




@router.get(
    "/current-incharge",
    summary="Get current shift in-charge by station"
)
def get_current_shift_incharge(
    station_id: int = Query(...),
    db=Depends(get_db)
):
    print("DEBUG: station_id =", station_id)

    query = text("""
        SELECT
            ssi.id AS incharge_id,
            ssi.station_id,
            st.station_name,
            ssi.shift_id,
            sh.shift_name,
            sh.start_time,
            sh.end_time,
            u.user_id,
            u.first_name,
            u.last_name,
            u.designation,
            u.employee_code,
            u.email,
            ssi.responsibility_from
        FROM station_shift_incharge ssi
        JOIN users u ON u.user_id = ssi.user_id
        JOIN station st ON st.station_id = ssi.station_id
        JOIN shift sh ON sh.shift_id = ssi.shift_id
        WHERE ssi.station_id = :station_id
          AND ssi.responsibility_to IS NULL
        LIMIT 1
    """)

    row = db.execute(query, {"station_id": station_id}).mappings().first()

    print("DEBUG: RESULT =", row)

    if not row:
        raise HTTPException(
            status_code=404,
            detail="No active shift in-charge found for this station"
        )

    return row
class ShiftCreateSchema(BaseModel):
    shift_name: str
    start_time: time
    end_time: time
class ShiftUpdateSchema(BaseModel):
    shift_name: Optional[str] = None
    start_time: time = None
    end_time: time = None
class ShiftResponseSchema(BaseModel):
    shift_id: int
    shift_name: str
    start_time: time
    end_time: time
    model_config = {
        "from_attributes": True
    }

@router.get(
    "/handover-log",
    summary="Get all station shift incharge records"
)
def get_all_station_shift_incharge(db=Depends(get_db)):
    print("DEBUG: Fetching all station_shift_incharge records")

    query = text("""
        SELECT
            id,
            station_id,
            shift_id,
            user_id,
            responsibility_from,
            responsibility_to,
            handover_requested_at,
            handover_accepted_at,
            handover_to_user_id,
            comment_for_next_incharge,
            created_at
        FROM station_shift_incharge
        ORDER BY id DESC
    """)

    rows = db.execute(query).mappings().all()

    print(f"DEBUG: Rows fetched = {len(rows)}")

    return {
        "status": "success",
        "count": len(rows),
        "data": rows
    }

@router.post(
    "/",
    response_model=ShiftResponseSchema,
    summary="Create shift"
)
def create_shift(
    payload: ShiftCreateSchema,
    db=Depends(get_db)
):
    query = text("""
        INSERT INTO shift (shift_name, start_time, end_time)
        VALUES (:shift_name, :start_time, :end_time)
        RETURNING *
    """)

    result = db.execute(query, payload.model_dump())
    db.commit()
    return result.mappings().first()
@router.get(
    "/",
    response_model=list[ShiftResponseSchema],
    summary="Get all shifts"
)
def get_all_shifts(db=Depends(get_db)):
    query = text("""
        SELECT *
        FROM shift
        ORDER BY shift_id
    """)

    return db.execute(query).mappings().all()
@router.get(
    "/{shift_id}",
    response_model=ShiftResponseSchema,
    summary="Get shift by ID"
)
def get_shift_by_id(
    shift_id: int,
    db=Depends(get_db)
):
    query = text("""
        SELECT *
        FROM shift
        WHERE shift_id = :shift_id
    """)

    row = db.execute(query, {"shift_id": shift_id}).mappings().first()

    if not row:
        raise HTTPException(404, "Shift not found")

    return row
@router.put(
    "/{shift_id}",
    response_model=ShiftResponseSchema,
    summary="Update shift"
)
def update_shift(
    shift_id: int,
    payload: ShiftUpdateSchema,
    db=Depends(get_db)
):
    fields = []
    params = {"shift_id": shift_id}

    for k, v in payload.model_dump(exclude_unset=True).items():
        fields.append(f"{k} = :{k}")
        params[k] = v

    if not fields:
        raise HTTPException(400, "No fields to update")

    query = text(f"""
        UPDATE shift
        SET {", ".join(fields)}
        WHERE shift_id = :shift_id
        RETURNING *
    """)

    row = db.execute(query, params).mappings().first()
    db.commit()

    if not row:
        raise HTTPException(404, "Shift not found")

    return row
@router.delete(
    "/{shift_id}",
    summary="Delete shift"
)
def delete_shift(
    shift_id: int,
    db=Depends(get_db)
):
    query = text("""
        DELETE FROM shift
        WHERE shift_id = :shift_id
        RETURNING shift_id
    """)

    row = db.execute(query, {"shift_id": shift_id}).first()
    db.commit()

    if not row:
        raise HTTPException(404, "Shift not found")

    return {"status": "success", "message": "Shift deleted"}


