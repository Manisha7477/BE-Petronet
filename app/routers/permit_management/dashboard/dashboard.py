from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.crud.permit_management.dashboard.permit_counts import get_permit_dashboard_counts
from app.database import get_db

router = APIRouter(
    prefix="/dashboard",
    tags=["Dashboard"]
)


@router.get("/permit-counts")
def get_dashboard_permit_counts(
    db: Session = Depends(get_db)
):
    """
    Dashboard permit counts
    """
    return get_permit_dashboard_counts(db)
