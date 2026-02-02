from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app.schemas.MOC.StationSchema import StationBase
from app.crud.MOC.StationCrud import get_all_stations
from app.utils.UserAuthUtils import verify_access_token

router = APIRouter(prefix="/api/stations", tags=["Stations"])

@router.get("DD", response_model=List[StationBase], summary="Get all station list")
def fetch_all_stations(
    db: Session = Depends(get_db),
    current_user: str = Depends(verify_access_token)
):
    try:
        stations = get_all_stations(db)
        return stations  # ✅ FastAPI automatically converts list[dict] -> JSON
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
