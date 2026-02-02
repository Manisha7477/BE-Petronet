# app/schemas/erv_vehicle_inspection_schema.py
from pydantic import BaseModel
from typing import Optional
from datetime import date, datetime


class ERVVehicleInspectionBase(BaseModel):
    category_master_id: Optional[int] = None

    inspection_date: Optional[date] = None
    diesel: Optional[str] = None

    kilometer_reading: Optional[float] = None
    trail_run_kilometer: Optional[float] = None

    # Vehicle Conditions
    cleaning: Optional[str] = None
    head_lamp_condition: Optional[str] = None
    siren_condition: Optional[str] = None
    vvf_set_condition: Optional[str] = None
    brake_condition: Optional[str] = None
    tyre_condition: Optional[str] = None
    battery_voltage_condition: Optional[str] = None
    hydraulic_oil_level: Optional[str] = None
    hydraulic_tank_line_condition: Optional[str] = None
    rto_condition: Optional[str] = None
    ball_valve_condition: Optional[str] = None
    number_of_hose_pipe: Optional[int] = None
    hose_pipe_condition: Optional[str] = None

    # Observation
    any_observation: Optional[str] = None
    remarks: Optional[str] = None

    # Signatures
    driver_signature: Optional[str] = None
    technician_signature: Optional[str] = None

    created_at : Optional[datetime] = None
    created_by :Optional[int] = None
    updated_at: Optional[datetime] = None
    updated_by: Optional[int] = None

class ERVVehicleInspectionCreate(ERVVehicleInspectionBase):
    pass


class ERVVehicleInspectionUpdate(ERVVehicleInspectionBase):
    pass
