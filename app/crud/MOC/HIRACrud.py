# app/crud/hira_entry_crud.py
from sqlalchemy.orm import Session
from sqlalchemy import text
from app.schemas.MOC.HIRASchema import HiraEntryCreate

def insert_hira_entry_crud(db: Session, hira_data: HiraEntryCreate):
    try:
        query = text("""
            SELECT * FROM public.insert_hira_entry(
                :p_moc_request_no,
                :p_activity,
                :p_hazard,
                :p_consequence,
                :p_control_measures,
                :p_risk_level,
                :p_comments_initiator,
                :p_hira_reviewer_id,
                :p_created_by
            )
        """)

        result = db.execute(query, {
            "p_moc_request_no": hira_data.moc_request_no,
            "p_activity": hira_data.activity,
            "p_hazard": hira_data.hazard,
            "p_consequence": hira_data.consequence,
            "p_control_measures": hira_data.control_measures,
            "p_risk_level": hira_data.risk_level,
            "p_comments_initiator": hira_data.comments_initiator,
            "p_hira_reviewer_id": hira_data.hira_reviewer_id,
            "p_created_by": hira_data.created_by
        }).fetchall()

        db.commit()

        response = [
            {
                "code": row[0],
                "status": row[1],
                "message": row[2]
            }
            for row in result
        ]

        return {
            "statusCode": "0000",
            "statusMessage": "Success",
            "data": response
        }

    except Exception as e:
        db.rollback()
        return {
            "statusCode": "9999",
            "statusMessage": f"Error while inserting HIRA entry: {str(e)}",
            "data": []
        }





def update_hira_entry_crud(db: Session, data):
    """
    Calls PostgreSQL function public.update_hira_entry()
    Updates a HIRA entry and optionally records it in history.
    """
    try:
        query = text("""
            SELECT * FROM public.update_hira_entry(
                :p_moc_request_no,
                :p_hira_id,
                :p_activity,
                :p_hazard,
                :p_consequence,
                :p_control_measures,
                :p_risk_level,
                :p_comments_initiator,
                :p_hira_reviewer_id,
                :p_updated_by
            )
        """)
 
        result = db.execute(query, {
            "p_moc_request_no": data.moc_request_no,
            "p_hira_id": data.hira_id,
            "p_activity": data.activity,
            "p_hazard": data.hazard,
            "p_consequence": data.consequence,
            "p_control_measures": data.control_measures,
            "p_risk_level": data.risk_level,
            "p_comments_initiator": data.comments_initiator,
            "p_hira_reviewer_id": data.hira_reviewer_id,
            "p_updated_by": data.updated_by
        }).fetchone()
 
        # ✅ Commit after execution
        db.commit()
 
        if result:
            return {
                "statusCode": result.code,
                "status": result.status,
                "message": result.message
            }
        else:
            return {
                "statusCode": "9998",
                "status": "failed",
                "message": "No response from update_hira_entry function"
            }
 
    except Exception as e:
        db.rollback()  # 🔁 rollback on error
        return {
            "statusCode": "9999",
            "status": "failed",
            "message": f"Error while updating HIRA entry: {str(e)}"
        }