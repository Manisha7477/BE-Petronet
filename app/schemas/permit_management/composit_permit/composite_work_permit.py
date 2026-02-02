from pydantic import BaseModel
from typing import Optional
from datetime import datetime, date, time


class CompositeWorkPermitSchema(BaseModel):
    cwp_id: int

    serial_number: Optional[str]
    location: Optional[str]
    issued_to: Optional[str]
    description_of_work: Optional[str]

    work_from_time: Optional[time]
    work_from_date: Optional[date]
    work_to_time: Optional[time]
    work_to_date: Optional[date]

    jsa_ref_no: Optional[str]
    cross_reference_permits: Optional[str]
    isolation_certificate_ref: Optional[str]

    # A. General points for cold work
    a1_equipment_area_inspected: Optional[str]
    a2_surrounding_area_checked: Optional[str]
    a3_sewers_manholes_covered: Optional[str]
    a4_hazards_considered: Optional[str]
    a5_equipment_drained: Optional[str]
    a6_equipment_steamed_purged: Optional[str]
    a7_equipment_blinded_isolated: Optional[str]
    a8_equipment_water_flushed: Optional[str]
    a9_iron_sulphide_removed: Optional[str]
    a10_equipment_electrically_isolated: Optional[str]
    a11_gas_test: Optional[str]
    a12_fire_extinguisher_provided: Optional[str]
    a13_area_cordoned: Optional[str]
    a14_ventilation_lighting: Optional[str]

    # B. Hot work / confined space
    b1_escape_provided: Optional[str]
    b2_standby_personnel: Optional[str]
    b3_check_oil_gas_trapped: Optional[str]
    b4_shield_against_spark: Optional[str]
    b5_portable_equipment_grounded: Optional[str]
    b6_standby_for_confined_space: Optional[str]

    # C. Vehicle entry
    c1_peso_spark_elimination: Optional[str]

    # D. Excavation
    d1_excavation_clearance_obtained: Optional[str]

    # Remarks / hazards / PPE
    remarks_hazards: Optional[str]
    additional_requirements_precautions: Optional[str]

    # Authorization signatures
    issuer_name: Optional[str]
    issuer_designation: Optional[str]
    issuer_signature: Optional[str]

    receiver_role: Optional[str]
    receiver_name: Optional[str]
    receiver_signature: Optional[str]

    # Electrical permits
    electrical_isolation_required: Optional[bool]
    electrical_energization_required: Optional[bool]

    # Toolbox talk
    toolbox_talk_completed: Optional[bool]

    # Gas test
    gas_test_from_time: Optional[time]
    gas_test_to_time: Optional[time]
    gas_test_from_date: Optional[date]
    gas_test_to_date: Optional[date]

    gas_hcs_percent: Optional[str]
    gas_toxic_ppm: Optional[str]
    gas_o2_percent: Optional[str]

    gas_additional_precautions: Optional[str]

    gas_issuer_name: Optional[str]
    gas_issuer_designation: Optional[str]
    gas_issuer_signature: Optional[str]

    gas_receiver_name: Optional[str]
    gas_receiver_designation: Optional[str]
    gas_receiver_signature: Optional[str]

    # Closure
    closure_issuer_name: Optional[str]
    closure_issuer_designation: Optional[str]
    closure_issuer_signature: Optional[str]

    closure_receiver_role: Optional[str]
    closure_receiver_name: Optional[str]
    closure_receiver_signature: Optional[str]

    # System
    status: Optional[str]
    created_by: Optional[str]
    created_at: Optional[datetime]
    updated_at: Optional[datetime]

    class Config:
        orm_mode = True
