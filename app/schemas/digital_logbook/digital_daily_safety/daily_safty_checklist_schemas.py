from pydantic import BaseModel
from typing import Optional
from datetime import date, time, datetime


class DailySafetyChecklistBase(BaseModel):
    dsc_id: Optional[int] = None
    doc_no: Optional[str] = None
    shift: Optional[str] = None
    start_time: Optional[time] = None
    station: Optional[str] = None
    station_in_charge: Optional[str] = None
    checklist_date: Optional[date] = None
    prepared_by_name: Optional[str] = None
    reviewed_by_name: Optional[str] = None

    # ---------------- Section B – Fire Safety ----------------
    b1_water_level_satisfactory: Optional[bool] = None
    b1_water_level_remarks: Optional[str] = None
    b1_water_tank_level_1: Optional[str] = None
    b1_water_tank_level_2: Optional[str] = None
    b1_water_tank_level_3: Optional[str] = None

    b2_hydrant_pressure_maintained: Optional[bool] = None
    b2_hydrant_pressure_value: Optional[str] = None

    b3_fire_pump_diesel_batteries_good: Optional[bool] = None
    b3_diesel_tank_level_1: Optional[str] = None
    b3_diesel_tank_level_2: Optional[str] = None
    b3_diesel_tank_level_3: Optional[str] = None
    b3_valves_fully_open: Optional[str] = None
    b3_one_pump_start_pressure: Optional[str] = None
    b3_auto_start_system_developed: Optional[bool] = None
    b3_fire_water_pumps_egines_remarks: Optional[str] = None

    b4_fire_alarm_communication_working: Optional[bool] = None
    b4_remarks: Optional[str] = None

    b5_clean_agent_system_cylinders_filled: Optional[bool] = None
    b5_remarks: Optional[str] = None

    b6_any_unsafe_condition_fire_protection: Optional[bool] = None
    b6_remarks: Optional[str] = None

    b7_regular_surprise_check_testing_done: Optional[bool] = None
    b7_remarks: Optional[str] = None

    b8_wind_direction_displayed: Optional[bool] = None
    b8_remarks: Optional[str] = None

    b9_caution_signs_displayed: Optional[bool] = None
    b9_remarks: Optional[str] = None

    b10_fire_extinguishers_in_place_upto_date: Optional[bool] = None
    b10_remarks: Optional[str] = None

    b11_cctv_functioning: Optional[bool] = None
    b11_remarks: Optional[str] = None

    # ---------------- Security ----------------
    b_sec1_frisking_observation: Optional[str] = None
    b_sec1_frisking_remarks: Optional[str] = None

    b_sec2_boundary_wall_integrity_observation: Optional[str] = None
    b_sec2_remarks: Optional[str] = None

    b_sec3_emergency_gate_check_observation: Optional[str] = None
    b_sec3_remarks: Optional[str] = None

    b_sec4_ppe_usage_hazardous_area_observation: Optional[str] = None
    b_sec4_remarks: Optional[str] = None

    # ---------------- Emergency Vehicle ----------------
    c1_emergency_response_vehicle_reg_no: Optional[str] = None
    c1_emergency_maintenance_vehicle_reg_no: Optional[str] = None
    c1_fire_tender_reg_no: Optional[str] = None
    c1_gypsy_reg_no: Optional[str] = None
    c1_remarks: Optional[str] = None

    c2_observation: Optional[str] = None
    c2_remarks: Optional[str] = None

    # ---------------- Electrical Area ----------------
    d1_transformer_yard_gate_closed_observation: Optional[str] = None
    d1_remarks: Optional[str] = None

    d2_authorized_entry_only_observation: Optional[str] = None
    d2_remarks: Optional[str] = None

    d3_any_oil_leak_observed: Optional[str] = None
    d3_remarks: Optional[str] = None

    d4_housekeeping_in_order: Optional[str] = None
    d4_remarks: Optional[str] = None

    d5_temporary_electrical_connection_exists: Optional[str] = None
    d5_remarks: Optional[str] = None

    d6_substation_housekeeping_in_order: Optional[str] = None
    d6_remarks: Optional[str] = None

    # ---------------- Product Pump House ----------------
    e1_electrical_connections_sound: Optional[bool] = None
    e1_remarks: Optional[str] = None

    e2_earthing_proper: Optional[bool] = None
    e2_remarks: Optional[str] = None

    e3_gauges_pumps_working: Optional[bool] = None
    e3_remarks: Optional[str] = None

    e4_safety_guards_in_position: Optional[bool] = None
    e4_remarks: Optional[str] = None

    e5_abnormal_vibration_noise: Optional[bool] = None
    e5_remarks: Optional[str] = None

    e6_portable_extinguishers_in_position: Optional[bool] = None
    e6_remarks: Optional[str] = None

    e7_any_product_leak_unsafe_condition: Optional[bool] = None
    e7_remarks: Optional[str] = None

    e8_housekeeping_in_order: Optional[bool] = None
    e8_remarks: Optional[str] = None

    e9_hydrocarbon_detection_system_working: Optional[bool] = None
    e9_remarks: Optional[str] = None

    e10_last_fire_drill_done_on: Optional[str] = None
    e10_remarks: Optional[str] = None

    e11_fire_water_monitors_hoses_good_condition: Optional[bool] = None
    e11_remarks: Optional[str] = None


    created_at : Optional[datetime] = None
    created_by :Optional[int] = None
    updated_at: Optional[datetime] = None
    updated_by: Optional[int] = None


class DailySafetyChecklistCreate(DailySafetyChecklistBase):
    pass


class DailySafetyChecklistUpdate(DailySafetyChecklistBase):
    pass
