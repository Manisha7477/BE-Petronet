from sqlalchemy.orm import Session
from datetime import datetime
from app.models.employees_info.user_vehicle import UserVehicle
from app.models.employees_info.user_vehicle_history import UserVehicleHistory
from app.schemas.employees_info.user_vehicle_schemas import (
    UserVehicleCreate,
    UserVehicleUpdate
)


# --------------------------------
# Helper: Create History Snapshot
# --------------------------------
def get_user_vehicle_by_id(db: Session, vehicle_id: int):
    return db.query(UserVehicle).filter(
        UserVehicle.id == vehicle_id
    ).first()
def create_vehicle_history(db: Session, vehicle: UserVehicle):
    history = UserVehicleHistory(
        user_id=vehicle.user_id,
        vehicle_type=vehicle.vehicle_type,
        vehicle_make=vehicle.vehicle_make,
        vehicle_model=vehicle.vehicle_model,
        color=vehicle.color,
        fuel_type=vehicle.fuel_type,
        vehicle_registration_no=vehicle.vehicle_registration_no,
        rc_expiry_date=vehicle.rc_expiry_date,
        insurance_provider=vehicle.insurance_provider,
        insurance_policy_number=vehicle.insurance_policy_number,
        insurance_expiry_date=vehicle.insurance_expiry_date,
        puc_expiry_date=vehicle.puc_expiry_date,
        document_upload=vehicle.document_upload,
        history_created_at=datetime.utcnow()
    )
    db.add(history)


# --------------------------------
# CREATE
# --------------------------------
def create_user_vehicle(db: Session, payload: UserVehicleCreate):
    vehicle = UserVehicle(**payload.dict())
    db.add(vehicle)
    db.commit()
    db.refresh(vehicle)

    create_vehicle_history(db, vehicle)
    db.commit()

    return vehicle


# --------------------------------
# READ (by user)
# --------------------------------
def get_user_vehicles(db: Session, user_id: int):
    return db.query(UserVehicle).filter(
        UserVehicle.user_id == user_id
    ).all()


# --------------------------------
# UPDATE
# --------------------------------
def update_user_vehicle(
    db: Session,
    vehicle_id: int,
    payload: UserVehicleUpdate
):
    vehicle = db.query(UserVehicle).filter(
        UserVehicle.id == vehicle_id
    ).first()

    if not vehicle:
        return None

    for key, value in payload.dict(exclude_unset=True).items():
        setattr(vehicle, key, value)

    vehicle.modified_date = datetime.utcnow()

    create_vehicle_history(db, vehicle)

    db.commit()
    db.refresh(vehicle)
    return vehicle


# --------------------------------
# DELETE
# --------------------------------
def delete_user_vehicle(db: Session, vehicle_id: int):
    vehicle = db.query(UserVehicle).filter(
        UserVehicle.id == vehicle_id
    ).first()

    if not vehicle:
        return None

    create_vehicle_history(db, vehicle)

    db.delete(vehicle)
    db.commit()
    return True


# --------------------------------
# HISTORY
# --------------------------------
def get_vehicle_history(db: Session, user_id: int):
    return db.query(UserVehicleHistory).filter(
        UserVehicleHistory.user_id == user_id
    ).order_by(UserVehicleHistory.history_created_at.desc()).all()
