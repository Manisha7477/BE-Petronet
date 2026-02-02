from pydantic import BaseModel
from typing import Optional, Type, TypeVar
from datetime import date, time
from fastapi import Form

T = TypeVar("T", bound="CompositeWorkPermitBase")


class CompositeWorkPermitBase(BaseModel):
    serial_number: Optional[str] = None
    location: Optional[str] = None
    issued_to: Optional[str] = None
    description_of_work: Optional[str] = None

    work_from_time: Optional[time] = None
    work_from_date: Optional[date] = None
    work_to_time: Optional[time] = None
    work_to_date: Optional[date] = None

    jsa_ref_no: Optional[str] = None
    cross_reference_permits: Optional[str] = None
    isolation_certificate_ref: Optional[str] = None

    a1_equipment_area_inspected: Optional[str] = None
    a2_surrounding_area_checked: Optional[str] = None
    a3_sewers_manholes_covered: Optional[str] = None
    a4_hazards_considered: Optional[str] = None
    a5_equipment_drained: Optional[str] = None
    a6_equipment_steamed_purged: Optional[str] = None
    a7_equipment_blinded_isolated: Optional[str] = None
    a8_equipment_water_flushed: Optional[str] = None
    a9_iron_sulphide_removed: Optional[str] = None
    a10_equipment_electrically_isolated: Optional[str] = None
    a11_gas_test: Optional[str] = None
    a12_fire_extinguisher_provided: Optional[str] = None
    a13_area_cordoned: Optional[str] = None
    a14_ventilation_lighting: Optional[str] = None

    b1_escape_provided: Optional[str] = None
    b2_standby_personnel: Optional[str] = None
    b3_check_oil_gas_trapped: Optional[str] = None
    b4_shield_against_spark: Optional[str] = None
    b5_portable_equipment_grounded: Optional[str] = None
    b6_standby_for_confined_space: Optional[str] = None

    c1_peso_spark_elimination: Optional[str] = None
    d1_excavation_clearance_obtained: Optional[str] = None

    remarks_hazards: Optional[str] = None
    additional_requirements_precautions: Optional[str] = None

    issuer_name: Optional[str] = None
    issuer_designation: Optional[str] = None
    issuer_signature: Optional[str] = None

    receiver_role: Optional[str] = None
    receiver_name: Optional[str] = None
    receiver_signature: Optional[str] = None

    electrical_isolation_required: Optional[bool] = None
    electrical_energization_required: Optional[bool] = None
    toolbox_talk_completed: Optional[bool] = None

    gas_test_from_time: Optional[time] = None
    gas_test_to_time: Optional[time] = None
    gas_test_from_date: Optional[date] = None
    gas_test_to_date: Optional[date] = None

    gas_hcs_percent: Optional[str] = None
    gas_toxic_ppm: Optional[str] = None
    gas_o2_percent: Optional[str] = None

    gas_additional_precautions: Optional[str] = None

    gas_issuer_name: Optional[str] = None
    gas_issuer_designation: Optional[str] = None
    gas_issuer_signature: Optional[str] = None

    gas_receiver_name: Optional[str] = None
    gas_receiver_designation: Optional[str] = None
    gas_receiver_signature: Optional[str] = None

    closure_issuer_name: Optional[str] = None
    closure_issuer_designation: Optional[str] = None
    closure_issuer_signature: Optional[str] = None

    closure_receiver_role: Optional[str] = None
    closure_receiver_name: Optional[str] = None
    closure_receiver_signature: Optional[str] = None

    status: Optional[str] = None
    created_by: Optional[str] = None

    # =================================================
    # FORM SUPPORT FOR MULTIPART
    # =================================================
    @classmethod
    def as_form(
        cls: Type[T],

        serial_number: Optional[str] = Form(None),
        location: Optional[str] = Form(None),
        issued_to: Optional[str] = Form(None),
        description_of_work: Optional[str] = Form(None),

        work_from_time: Optional[time] = Form(None),
        work_from_date: Optional[date] = Form(None),
        work_to_time: Optional[time] = Form(None),
        work_to_date: Optional[date] = Form(None),

        jsa_ref_no: Optional[str] = Form(None),
        cross_reference_permits: Optional[str] = Form(None),
        isolation_certificate_ref: Optional[str] = Form(None),

        a1_equipment_area_inspected: Optional[str] = Form(None),
        a2_surrounding_area_checked: Optional[str] = Form(None),
        a3_sewers_manholes_covered: Optional[str] = Form(None),
        a4_hazards_considered: Optional[str] = Form(None),
        a5_equipment_drained: Optional[str] = Form(None),
        a6_equipment_steamed_purged: Optional[str] = Form(None),
        a7_equipment_blinded_isolated: Optional[str] = Form(None),
        a8_equipment_water_flushed: Optional[str] = Form(None),
        a9_iron_sulphide_removed: Optional[str] = Form(None),
        a10_equipment_electrically_isolated: Optional[str] = Form(None),
        a11_gas_test: Optional[str] = Form(None),
        a12_fire_extinguisher_provided: Optional[str] = Form(None),
        a13_area_cordoned: Optional[str] = Form(None),
        a14_ventilation_lighting: Optional[str] = Form(None),

        b1_escape_provided: Optional[str] = Form(None),
        b2_standby_personnel: Optional[str] = Form(None),
        b3_check_oil_gas_trapped: Optional[str] = Form(None),
        b4_shield_against_spark: Optional[str] = Form(None),
        b5_portable_equipment_grounded: Optional[str] = Form(None),
        b6_standby_for_confined_space: Optional[str] = Form(None),

        c1_peso_spark_elimination: Optional[str] = Form(None),
        d1_excavation_clearance_obtained: Optional[str] = Form(None),

        remarks_hazards: Optional[str] = Form(None),
        additional_requirements_precautions: Optional[str] = Form(None),

        issuer_name: Optional[str] = Form(None),
        issuer_designation: Optional[str] = Form(None),
        issuer_signature: Optional[str] = Form(None),

        receiver_role: Optional[str] = Form(None),
        receiver_name: Optional[str] = Form(None),
        receiver_signature: Optional[str] = Form(None),

        electrical_isolation_required: Optional[bool] = Form(None),
        electrical_energization_required: Optional[bool] = Form(None),
        toolbox_talk_completed: Optional[bool] = Form(None),

        gas_test_from_time: Optional[time] = Form(None),
        gas_test_to_time: Optional[time] = Form(None),
        gas_test_from_date: Optional[date] = Form(None),
        gas_test_to_date: Optional[date] = Form(None),

        gas_hcs_percent: Optional[str] = Form(None),
        gas_toxic_ppm: Optional[str] = Form(None),
        gas_o2_percent: Optional[str] = Form(None),

        gas_additional_precautions: Optional[str] = Form(None),

        gas_issuer_name: Optional[str] = Form(None),
        gas_issuer_designation: Optional[str] = Form(None),
        gas_issuer_signature: Optional[str] = Form(None),

        gas_receiver_name: Optional[str] = Form(None),
        gas_receiver_designation: Optional[str] = Form(None),
        gas_receiver_signature: Optional[str] = Form(None),

        closure_issuer_name: Optional[str] = Form(None),
        closure_issuer_designation: Optional[str] = Form(None),
        closure_issuer_signature: Optional[str] = Form(None),

        closure_receiver_role: Optional[str] = Form(None),
        closure_receiver_name: Optional[str] = Form(None),
        closure_receiver_signature: Optional[str] = Form(None),

        status: Optional[str] = Form(None),
        created_by: Optional[str] = Form(None),
    ) -> T:
        return cls(**locals())


class CompositeWorkPermitCreate(CompositeWorkPermitBase):
    pass


class CompositeWorkPermitUpdate(CompositeWorkPermitBase):
    pass
