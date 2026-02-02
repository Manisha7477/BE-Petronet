# app/routers/hira_entry_router.py
from fastapi import APIRouter, Depends, BackgroundTasks
from sqlalchemy.orm import Session
from app.crud import NotificationCrud
from app.database import get_db
from app.utils.UserAuthUtils import verify_access_token
from app.crud.MOC.HIRACrud import insert_hira_entry_crud, update_hira_entry_crud
from app.schemas.MOC.HIRASchema import HiraEntryCreate, UpdateHIRAEntry

router = APIRouter(prefix="/HIRA", tags=["HIRA"])
@router.post("/InsertHira")
async def insert_hira_entry(
    hira_data: HiraEntryCreate,
    db: Session = Depends(get_db),
    background_tasks: BackgroundTasks = None,
       current_user: str = Depends(verify_access_token)

):
    #  1. Insert HIRA entry
    result = insert_hira_entry_crud(db, hira_data)

    #  2. Trigger notification + email to HIRA reviewer
    await NotificationCrud.handle_moc_create_notifications(
        db=db,
        request=hira_data,
        result=result,
        background_tasks=background_tasks
    )

    return {
        "status": "success",
        "message": "HIRA entry inserted and reviewer notified",
        "result": result
    }

@router.put("/UpdateHira")
def update_hira_entry(
    data: UpdateHIRAEntry,
    db: Session = Depends(get_db),
       current_user: str = Depends(verify_access_token)

):
    """
    Update an existing HIRA entry for a given MOC request.
    """
    response = update_hira_entry_crud(db, data)
    return {"detail": response}