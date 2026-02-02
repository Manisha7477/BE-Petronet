from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from typing import Optional
from sqlalchemy import text
from sqlalchemy.orm import Session
from datetime import date

from app.database import get_db

router = APIRouter(
    prefix="/shift-handover-task",
    tags=["Shift Handover Task"]
)

# =====================================================
# SCHEMAS (ALL FIELDS)
# =====================================================

class ShiftHandoverTaskCreate(BaseModel):

    pending_task: Optional[str]
    due_date: Optional[date]
    assigned_to: Optional[int]
    priority: Optional[str]   # High / Medium / Low


class ShiftHandoverTaskUpdate(ShiftHandoverTaskCreate):
    pass


# =====================================================
# POST — CREATE TASK
# =====================================================

@router.post("/")
def create_shift_handover_task(
    payload: ShiftHandoverTaskCreate,
    db: Session = Depends(get_db)
):
    query = text("""
        INSERT INTO shift_handover_task (
            pending_task,
            due_date,
            assigned_to,
            priority
        )
        VALUES (
            :pending_task,
            :due_date,
            :assigned_to,
            :priority
        )
        RETURNING task_id
    """)

    result = db.execute(query, payload.dict())
    db.commit()

    return {
        "message": "Shift handover task created successfully",
        "task_id": result.scalar()
    }


# =====================================================
# PUT — FULL UPDATE (ALL FIELDS)
# =====================================================

@router.put("/{task_id}")
def update_shift_handover_task(
    task_id: int,
    payload: ShiftHandoverTaskUpdate,
    db: Session = Depends(get_db)
):
    params = payload.dict()
    params["id"] = task_id

    query = text("""
        UPDATE shift_handover_task
        SET
            pending_task = :pending_task,
            due_date = :due_date,
            assigned_to = :assigned_to,
            priority = :priority
        WHERE task_id = :id
    """)

    result = db.execute(query, params)
    db.commit()

    if result.rowcount == 0:
        raise HTTPException(
            status_code=404,
            detail="Shift handover task not found"
        )

    return {"message": "Shift handover task updated successfully"}


# =====================================================
# DELETE
# =====================================================

@router.delete("/{task_id}")
def delete_shift_handover_task(
    task_id: int,
    db: Session = Depends(get_db)
):
    result = db.execute(
        text("""
            DELETE FROM shift_handover_task
            WHERE task_id = :id
        """),
        {"id": task_id}
    )
    db.commit()

    if result.rowcount == 0:
        raise HTTPException(
            status_code=404,
            detail="Shift handover task not found"
        )

    return {"message": "Shift handover task deleted successfully"}
