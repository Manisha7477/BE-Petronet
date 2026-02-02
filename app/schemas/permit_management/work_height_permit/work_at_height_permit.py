from pydantic import BaseModel
from typing import Optional
from datetime import datetime, date, time


class WorkAtHeightPermitSchema(BaseModel):
    whp_id: int

    serial_number: Optional[str]
    section_contractor_name: Optional[str]
    nature_of_work: Optional[str]

    work_from_time: Optional[time]
    work_from_date: Optional[date]
    work_to_time: Optional[time]
    work_to_date: Optional[date]

    location: Optional[str]

    sc1_equipment_work_area_inspected: Optional[str]
    sc2_surrounding_area_checked: Optional[str]
    sc3_sewers_manholes_covered: Optional[str]
    sc4_scaffolds_ladders_checked: Optional[str]
    sc5_materials_fall_protected: Optional[str]
    sc6_isi_marked_belts_helmets: Optional[str]
    sc7_contractor_fit_for_height: Optional[str]
    sc8_instructions_given: Optional[str]
    sc9_proper_illumination: Optional[str]
    sc10_adequate_platform_space: Optional[str]
    sc11_proper_exit_means: Optional[str]
    sc12_precautionary_tags_boards: Optional[str]
    sc13_portable_equipment_earthed: Optional[str]
    sc14_elcb_switches_provided: Optional[str]
    sc15_standby_supervision_provided: Optional[str]
    sc16_workers_trained_safety_belts: Optional[str]
    sc17_operations_incharge_informed: Optional[str]
    sc18_area_cordoned_off: Optional[str]
    sc19_precautions_against_public_traffic: Optional[str]
    sc20_fire_extinguisher_provided: Optional[str]

    special_instructions: Optional[str]
    additional_remarks: Optional[str]

    issuer_designation: Optional[str]
    issuer_name: Optional[str]
    issuer_signature: Optional[str]

    receiver_role: Optional[str]
    receiver_name: Optional[str]
    receiver_signature: Optional[str]

    electrical_isolation_required: Optional[bool]
    electrical_energization_required: Optional[bool]
    toolbox_talk_required: Optional[bool]

    renewal_from_date: Optional[date]
    renewal_from_time: Optional[time]
    renewal_to_date: Optional[date]
    renewal_to_time: Optional[time]

    renewal_issuer_name: Optional[str]
    renewal_issuer_designation: Optional[str]
    renewal_issuer_signature: Optional[str]

    renewal_receiver_name: Optional[str]
    renewal_receiver_designation: Optional[str]
    renewal_receiver_signature: Optional[str]

    renewal_toolbox_talk: Optional[bool]

    closure_issuer_designation: Optional[str]
    closure_issuer_name: Optional[str]
    closure_issuer_signature: Optional[str]

    closure_receiver_role: Optional[str]
    closure_receiver_name: Optional[str]
    closure_receiver_signature: Optional[str]

    job_completion_time: Optional[time]
    job_completion_date: Optional[date]
    work_status: Optional[str]

    status: Optional[str]
    created_by: Optional[str]
    created_at: Optional[datetime]
    updated_at: Optional[datetime]

    class Config:
        orm_mode = True
