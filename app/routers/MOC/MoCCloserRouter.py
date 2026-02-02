from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.schemas.MOC.MoCCloser import MoCClosureCreate, MoCClosureOut, MoCClosureUpdate
from app.crud.MOC.MoCCloserCrud import create_moc_closure, update_moc_closure_by_request_id
from app.utils.UserAuthUtils import verify_access_token
from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Query
from app.models.MOC.MocRequestModel import MoCRequest
from app.crud.NotificationCrud import notify_closure_completed
from app.models.UserModel import User
 
 
 
router = APIRouter(prefix="/moc_closures", tags=["MOC Closures"])
 
 
 
@router.post("/", response_model=MoCClosureOut)
async def create_moc_closure_api(
    moc: MoCClosureCreate,
    db: Session = Depends(get_db),
    background_tasks: BackgroundTasks = None,
    current_user: dict = Depends(verify_access_token)
):
    """Create new MoC Closure via PostgreSQL function"""
    result = create_moc_closure(db, moc)
 
    if moc.status and str(moc.status).strip().lower() == "closed":
        moc_request = (
            db.query(MoCRequest)
            .filter(MoCRequest.moc_request_id == moc.moc_request_id)
            .first()
        )
        if not moc_request:
            print(f" MOC request not found for closure ID {moc.moc_request_id}")
            return result
 
        # Get user directly by user_id from token
        user_id = str(current_user.get("username"))  # Since token has user_id in username field
        if user_id.isdigit():
            user = db.query(User).filter(User.user_id == int(user_id)).first()
            print(f"DEBUG: Found user by ID: {user.first_name} {user.last_name} (ID: {user.user_id})")
        else:
            print(f"DEBUG: Invalid user_id in token: {user_id}")
            return result
 
        await notify_closure_completed(db, result, moc_request, user, background_tasks)
 
    return result
 


@router.put("/request/{moc_request_id}", response_model=MoCClosureOut)
def update_moc_closure_api(moc_request_id: int, moc: MoCClosureUpdate, db: Session = Depends(get_db),background_tasks: BackgroundTasks = None,
   current_user: str = Depends(verify_access_token)
):
    """Update all fields of MoC Closure via PostgreSQL function"""
    return update_moc_closure_by_request_id(db, moc_request_id, moc)
