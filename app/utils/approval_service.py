from app.utils.access_service import issue_token
from app.utils.sql_utils import fetch_one


def approve_access(conn, approval_id, approver_user, approver_station, ip, lat, lon):
    approval = fetch_one(
        conn,
        """
        SELECT *
        FROM location_access_approval
        WHERE id = :id
          AND approved_by_station_id = :station
        """,
        {"id": approval_id, "station": approver_station}
    )

    if not approval:
        raise Exception("Invalid approval")

    return issue_token(
        conn,
        approval["requested_by_user_id"],
        approval["requested_station_id"],
        ip,
        lat,
        lon,
        "APPROVAL",
        approved_by=approver_user
    )



