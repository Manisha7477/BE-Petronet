from datetime import datetime
from sqlalchemy import text
from typing import Optional
from sqlalchemy.orm import Session
from fastapi import HTTPException
from app.schemas.MOC.MOCSchema import MOCRequest, MOCStatusCountRequest, MOCRequestDetail



def insert_moc_request_service(
    db: Session,
    req: MOCRequest
):
    try:
        # ------------------------------------------------------------
        # 0️⃣ Basic validation
        # ------------------------------------------------------------
        if not req.created_by:
            raise Exception("created_by is required in request payload")

        # ------------------------------------------------------------
        # 1️⃣ Resolve user_id from created_by
        # ------------------------------------------------------------
        user_id_sql = text("""
            SELECT user_id
            FROM users
            WHERE username = :username
            LIMIT 1
        """)

        user_id = db.execute(
            user_id_sql,
            {"username": req.created_by}
        ).scalar()

        if not user_id:
            raise Exception(
                f"User not found for username: {req.created_by}"
            )

        # ------------------------------------------------------------
        # 2️⃣ Generate MOC request number
        # ------------------------------------------------------------
        moc_no_sql = text("""
            SELECT public.generate_moc_request_no(:user_id)
        """)

        moc_request_no = db.execute(
            moc_no_sql,
            {"user_id": user_id}
        ).scalar_one()

        # ------------------------------------------------------------
        # 3️⃣ Prepare parameters (IMPORTANT PART)
        # ------------------------------------------------------------
        params = req.dict(exclude_unset=True)

        OPTIONAL_FIELDS = [
            "reviewer_comments",
            "approver_comments",
            "sic_comments",
            "attachments",
            "comments",
            "hira_approved_date",
            "sic_approved_date",
            "approved_date",
            "closure_date",
            "closure_comments",
            "objectives_achieved",
            "other_aspects",
            "other_units_impacted",
            "statutory_approval_details",
        ]

        # Ensure all optional SQL binds exist
        for field in OPTIONAL_FIELDS:
            params.setdefault(field, None)

        params.update({
            "moc_request_no": moc_request_no,
            "created_by": req.created_by,
            "updated_by": req.updated_by or req.created_by
        })

        # ------------------------------------------------------------
        # 4️⃣ Insert into moc_requests
        # ------------------------------------------------------------
        insert_moc_sql = text("""
            INSERT INTO public.moc_requests (
                moc_request_no,
                station_name,
                title,
                "date",
                priority,
                modification_type,
                time_limit,
                shutdown_required,
                present_system,
                proposed_change,
                justification,
                objectives,
                other_units_impacted,
                statutory_approval_required,
                statutory_approval_details,
                impact_of_modification,
                consequences_non_implementation,
                hse,
                efficiency,
                quality,
                reliability,
                other_aspects,
                objectives_achieved,
                attachments,
                comments,

                reviewer_comments,
                approver_comments,
                sic_comments,

                status,
                is_active,
                submission_date,

                hira_approved_date,
                sic_approved_date,
                approved_date,
                closure_date,
                closure_comments,

                created_by,
                updated_by,
                created_at,
                updated_at
            )
            VALUES (
                :moc_request_no,
                :station_name,
                :title,
                :date,
                :priority,
                :modification_type,
                :time_limit,
                :shutdown_required,
                :present_system,
                :proposed_change,
                :justification,
                :objectives,
                :other_units_impacted,
                :statutory_approval_required,
                :statutory_approval_details,
                :impact_of_modification,
                :consequences_non_implementation,
                :hse,
                :efficiency,
                :quality,
                :reliability,
                :other_aspects,
                :objectives_achieved,
                :attachments,
                :comments,

                :reviewer_comments,
                :approver_comments,
                :sic_comments,

                :status,
                :is_active,
                :submission_date,

                :hira_approved_date,
                :sic_approved_date,
                :approved_date,
                :closure_date,
                :closure_comments,

                :created_by,
                :updated_by,
                NOW(),
                NOW()
            )
            RETURNING *;
        """)

        inserted_row = db.execute(
            insert_moc_sql,
            params
        ).mappings().one()

        # ------------------------------------------------------------
        # 5️⃣ Insert snapshot into moc_request_history
        # ------------------------------------------------------------
        history_sql = text("""
            INSERT INTO public.moc_request_history (
                moc_request_no,
                station_name,
                title,
                "date",
                priority,
                modification_type,
                time_limit,
                shutdown_required,
                present_system,
                proposed_change,
                justification,
                objectives,
                other_units_impacted,
                statutory_approval_required,
                statutory_approval_details,
                impact_of_modification,
                consequences_non_implementation,
                hse,
                efficiency,
                quality,
                reliability,
                other_aspects,
                objectives_achieved,
                attachments,
                comments,

                reviewer_comments,
                approver_comments,
                sic_comments,

                status,
                is_active,
                submission_date,

                hira_approved_date,
                sic_approved_date,
                approved_date,
                closure_date,
                closure_comments,

                created_by,
                updated_by,
                created_at,
                updated_at
            )
            SELECT
                moc_request_no,
                station_name,
                title,
                "date",
                priority,
                modification_type,
                time_limit,
                shutdown_required,
                present_system,
                proposed_change,
                justification,
                objectives,
                other_units_impacted,
                statutory_approval_required,
                statutory_approval_details,
                impact_of_modification,
                consequences_non_implementation,
                hse,
                efficiency,
                quality,
                reliability,
                other_aspects,
                objectives_achieved,
                attachments,
                comments,

                reviewer_comments,
                approver_comments,
                sic_comments,

                status,
                is_active,
                submission_date,

                hira_approved_date,
                sic_approved_date,
                approved_date,
                closure_date,
                closure_comments,

                created_by,
                updated_by,
                created_at,
                updated_at
            FROM public.moc_requests
            WHERE moc_request_no = :moc_request_no
        """)

        db.execute(
            history_sql,
            {"moc_request_no": moc_request_no}
        )

        # ------------------------------------------------------------
        # 6️⃣ Commit
        # ------------------------------------------------------------
        db.commit()

        return {
            "status": "0000 | Success",
            "data": dict(inserted_row)
        }

    except Exception as e:
        db.rollback()
        raise e
    
    
def get_moc_request_by_no(db: Session, moc_request_no: str) -> Optional[MOCRequestDetail]:
    """
    Fetch a single MOC request record by its request number.
    Assumes a PostgreSQL function `public.get_moc_request(:moc_request_no)` returns JSON-like records.
    """
    try:
        moc_request_no = moc_request_no.strip()
        sql = text("SELECT * FROM public.get_moc_request(:moc_request_no);")
        result = db.execute(sql, {"moc_request_no": moc_request_no})
        rows = result.fetchall()
 
        if not rows:
            return None
 
        # Convert each row into a dict
        moc_records = [dict(row._mapping) for row in rows]
 
        # If function returns multiple rows, assume first one is main record
        moc_record = moc_records[0]
 
        # Ensure JSON serializable data for nested items
        if "hira_entries" in moc_record and moc_record["hira_entries"] and isinstance(moc_record["hira_entries"], str):
            import json
            try:
                moc_record["hira_entries"] = json.loads(moc_record["hira_entries"])
            except json.JSONDecodeError:
                moc_record["hira_entries"] = []
 
        return MOCRequestDetail(**moc_record)
 
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Database error: {str(e)}") from e
 
 

def get_moc_status_summary_by_user(db: Session, req: MOCStatusCountRequest):
    try:
        sql = text("""
            SELECT public.get_moc_status_summary_by_user(:user_id)
        """)
        result = db.execute(sql, {"user_id": req.user_id}).scalar_one_or_none()
        return result or {}
    except Exception as e:
        db.rollback()
        return {"error": str(e)}
    
def get_sic_approved_model(db: Session):
    try:
        sql = text("""
                SELECT public.get_sic_approved()
        """)
        result = db.execute(sql).scalar_one_or_none()
        return result or {}
    except Exception as e:
        db.rollback()
        return {"error": str(e)}

def get_hira_approved_model(db: Session):
    try:
        sql = text("""
                SELECT public.get_hira_approved()
        """)
        result = db.execute(sql).scalar_one_or_none()
        return result or {}
    except Exception as e:
        db.rollback()
        return {"error": str(e)}
    
def get_submitted_model(db: Session):
    try:
        sql = text("""
                SELECT public.get_submitted()
        """)
        result = db.execute(sql).scalar_one_or_none()
        return result or {}
    except Exception as e:
        db.rollback()
        return {"error": str(e)}
    
from sqlalchemy import text

def update_moc_request_service(db, request):
    try:
        update_query = text("""
    UPDATE public.moc_requests
    SET
        station_name = :station_name,
        title = :title,
        date = :date,
        priority = :priority,
        modification_type = :modification_type,
        time_limit = :time_limit,
        shutdown_required = :shutdown_required,
        present_system = :present_system,
        proposed_change = :proposed_change,
        justification = :justification,
        objectives = :objectives,
        other_units_impacted = :other_units_impacted,
        statutory_approval_required = :statutory_approval_required,
        statutory_approval_details = :statutory_approval_details,
        impact_of_modification = :impact_of_modification,
        consequences_non_implementation = :consequences_non_implementation,
        hse = :hse,
        efficiency = :efficiency,
        quality = :quality,
        reliability = :reliability,
        other_aspects = :other_aspects,
        objectives_achieved = :objectives_achieved,
        attachments = :attachments,
        comments = :comments,

        reviewer_comments = COALESCE(:reviewer_comments, reviewer_comments),
        approver_comments = COALESCE(:approver_comments, approver_comments),
        sic_comments      = COALESCE(:sic_comments, sic_comments),
        closure_comments = COALESCE(:closure_comments, closure_comments),

        submission_date    = COALESCE(:submission_date, submission_date),
        hira_approved_date = COALESCE(:hira_approved_date, hira_approved_date),
        sic_approved_date  = COALESCE(:sic_approved_date, sic_approved_date),
        approved_date      = COALESCE(:approved_date, approved_date),
        closure_date       = COALESCE(:closure_date, closure_date),

        status = :status,
        is_active = :is_active,
        updated_by = :updated_by,
        updated_at = NOW()
    WHERE moc_request_no = :moc_request_no
""")
        result = db.execute(update_query, vars(request))

        if result.rowcount == 0:
            db.rollback()
            return {"status": "error", "message": "MOC Request not found"}

        # 2️⃣ INSERT HISTORY SNAPSHOT
        history_query = text("""
            INSERT INTO public.moc_request_history (
                moc_request_no,
                station_name,
                title,
                date,
                priority,
                modification_type,
                time_limit,
                shutdown_required,
                present_system,
                proposed_change,
                justification,
                objectives,
                other_units_impacted,
                statutory_approval_required,
                statutory_approval_details,
                impact_of_modification,
                consequences_non_implementation,
                hse,
                efficiency,
                quality,
                reliability,
                other_aspects,
                objectives_achieved,
                attachments,
                comments,
                reviewer_comments,
                approver_comments,
                sic_comments,
                status,
                is_active,
                submission_date,
                hira_approved_date,
                sic_approved_date,
                approved_date,
                closure_date,
                closure_comments,
                created_by,
                updated_by,
                created_at,
                updated_at
            )
            SELECT
                moc_request_no,
                station_name,
                title,
                date,
                priority,
                modification_type,
                time_limit,
                shutdown_required,
                present_system,
                proposed_change,
                justification,
                objectives,
                other_units_impacted,
                statutory_approval_required,
                statutory_approval_details,
                impact_of_modification,
                consequences_non_implementation,
                hse,
                efficiency,
                quality,
                reliability,
                other_aspects,
                objectives_achieved,
                attachments,
                comments,
                reviewer_comments,
                approver_comments,
                sic_comments,
                status,
                is_active,
                submission_date,
                hira_approved_date,
                sic_approved_date,
                approved_date,
                closure_date,
                closure_comments,
                updated_by,
                updated_by,
                NOW(),
                NOW()
            FROM public.moc_requests
            WHERE moc_request_no = :p_moc_request_no
        """)

        db.execute(history_query, {"p_moc_request_no": request.moc_request_no})

        db.commit()
        return {"status": "success", "message": "MOC updated successfully"}

    except Exception as e:
        db.rollback()
        return {"status": "error", "message": str(e)}



def get_all_engineer_details(db, user_id: int):
    try:
        query = text(f"SELECT * FROM public.get_all_engineer_details(:user_id)")
        result = db.execute(query, {"user_id": user_id}).fetchall()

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
        return {
            "statusCode": "9999",
            "statusMessage": f"Error while fetching engineer details: {str(e)}",
            "data": []
        }
    

def get_moc_requests_by_user(db, user_id: int):
    try:
        query = text("SELECT * FROM public.get_moc_requests_by_user(:user_id)")
        result = db.execute(query, {"user_id": user_id}).fetchall()

        data = [dict(row._mapping) for row in result]  # Convert rows → dict

        return {
            "statusCode": "0000",
            "statusMessage": "Success",
            "data": data
        }

    except Exception as e:
        return {
            "statusCode": "9999",
            "statusMessage": f"Error: {str(e)}",
            "data": []
        }
