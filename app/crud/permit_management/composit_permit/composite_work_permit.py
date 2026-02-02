from sqlalchemy.orm import Session
from sqlalchemy.sql import text


def get_all_cwp(db: Session):
    query = text("""
        SELECT
            cwp_id,
            serial_number,
            location,
            issued_to,
            description_of_work,
            work_from_time,
            work_from_date,
            work_to_time,
            work_to_date,
            jsa_ref_no,
            cross_reference_permits,
            isolation_certificate_ref,

            a1_equipment_area_inspected,
            a2_surrounding_area_checked,
            a3_sewers_manholes_covered,
            a4_hazards_considered,
            a5_equipment_drained,
            a6_equipment_steamed_purged,
            a7_equipment_blinded_isolated,
            a8_equipment_water_flushed,
            a9_iron_sulphide_removed,
            a10_equipment_electrically_isolated,
            a11_gas_test,
            a12_fire_extinguisher_provided,
            a13_area_cordoned,
            a14_ventilation_lighting,

            b1_escape_provided,
            b2_standby_personnel,
            b3_check_oil_gas_trapped,
            b4_shield_against_spark,
            b5_portable_equipment_grounded,
            b6_standby_for_confined_space,

            c1_peso_spark_elimination,
            d1_excavation_clearance_obtained,

            remarks_hazards,
            additional_requirements_precautions,

            issuer_name,
            issuer_designation,
            issuer_signature,

            receiver_role,
            receiver_name,
            receiver_signature,

            electrical_isolation_required,
            electrical_energization_required,

            toolbox_talk_completed,

            gas_test_from_time,
            gas_test_to_time,
            gas_test_from_date,
            gas_test_to_date,
            gas_hcs_percent,
            gas_toxic_ppm,
            gas_o2_percent,
            gas_additional_precautions,

            gas_issuer_name,
            gas_issuer_designation,
            gas_issuer_signature,

            gas_receiver_name,
            gas_receiver_designation,
            gas_receiver_signature,

            closure_issuer_name,
            closure_issuer_designation,
            closure_issuer_signature,

            closure_receiver_role,
            closure_receiver_name,
            closure_receiver_signature,

            status,
            created_by,
            created_at,
            updated_at
        FROM composite_work_permit
        ORDER BY cwp_id DESC
    """)

    result = db.execute(query).mappings().all()
    return result


def get_cwp_by_id(
    db: Session,
    cwp_id: int
):
    query = text("""
        SELECT
            cwp_id,
            serial_number,
            location,
            issued_to,
            description_of_work,
            work_from_time,
            work_from_date,
            work_to_time,
            work_to_date,
            jsa_ref_no,
            cross_reference_permits,
            isolation_certificate_ref,

            a1_equipment_area_inspected,
            a2_surrounding_area_checked,
            a3_sewers_manholes_covered,
            a4_hazards_considered,
            a5_equipment_drained,
            a6_equipment_steamed_purged,
            a7_equipment_blinded_isolated,
            a8_equipment_water_flushed,
            a9_iron_sulphide_removed,
            a10_equipment_electrically_isolated,
            a11_gas_test,
            a12_fire_extinguisher_provided,
            a13_area_cordoned,
            a14_ventilation_lighting,

            b1_escape_provided,
            b2_standby_personnel,
            b3_check_oil_gas_trapped,
            b4_shield_against_spark,
            b5_portable_equipment_grounded,
            b6_standby_for_confined_space,

            c1_peso_spark_elimination,
            d1_excavation_clearance_obtained,

            remarks_hazards,
            additional_requirements_precautions,

            issuer_name,
            issuer_designation,
            issuer_signature,

            receiver_role,
            receiver_name,
            receiver_signature,

            electrical_isolation_required,
            electrical_energization_required,

            toolbox_talk_completed,

            gas_test_from_time,
            gas_test_to_time,
            gas_test_from_date,
            gas_test_to_date,
            gas_hcs_percent,
            gas_toxic_ppm,
            gas_o2_percent,
            gas_additional_precautions,

            gas_issuer_name,
            gas_issuer_designation,
            gas_issuer_signature,

            gas_receiver_name,
            gas_receiver_designation,
            gas_receiver_signature,

            closure_issuer_name,
            closure_issuer_designation,
            closure_issuer_signature,

            closure_receiver_role,
            closure_receiver_name,
            closure_receiver_signature,

            status,
            created_by,
            created_at,
            updated_at
        FROM composite_work_permit
        WHERE cwp_id = :cwp_id
    """)

    result = db.execute(
        query,
        {"cwp_id": cwp_id}
    ).mappings().first()

    return result
