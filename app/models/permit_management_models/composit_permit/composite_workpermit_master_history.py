from sqlalchemy import Column, Integer, String, Date, Time, DateTime, Boolean, Text
from sqlalchemy.ext.declarative import declarative_base
from datetime import datetime
 
Base = declarative_base()
 
class CompositeWorkPermit(Base):
    __tablename__ = "composite_work_permit_history"
 
    history_id = Column(Integer, primary_key=True, autoincrement=True)
    cwp_id = Column(Integer, nullable=True)
    # =================================================
    # BASIC INFORMATION
    # =================================================
    serial_number = Column(String(100), nullable=True)
    location = Column(String(255), nullable=True)
 
    issued_to = Column(String(255), nullable=True)  # Dept/Section/Contractor
    description_of_work = Column(Text, nullable=True)
 
    work_from_time = Column(Time, nullable=True)
    work_from_date = Column(Date, nullable=True)
    work_to_time = Column(Time, nullable=True)
    work_to_date = Column(Date, nullable=True)
 
    jsa_ref_no = Column(String(100), nullable=True)
    cross_reference_permits = Column(String(100), nullable=True)
    isolation_certificate_ref = Column(String(100), nullable=True)
 
    # =================================================
    # WORK CHECKLIST - A. General points for cold work
    # (Store as Done / Not Req / NULL)
    # =================================================
    a1_equipment_area_inspected = Column(String(20), nullable=True)
    a2_surrounding_area_checked = Column(String(20), nullable=True)
    a3_sewers_manholes_covered = Column(String(20), nullable=True)
    a4_hazards_considered = Column(String(20), nullable=True)
    a5_equipment_drained = Column(String(20), nullable=True)
    a6_equipment_steamed_purged = Column(String(20), nullable=True)
    a7_equipment_blinded_isolated = Column(String(20), nullable=True)
    a8_equipment_water_flushed = Column(String(20), nullable=True)
    a9_iron_sulphide_removed = Column(String(20), nullable=True)
    a10_equipment_electrically_isolated = Column(String(20), nullable=True)
    a11_gas_test = Column(String(20), nullable=True)
    a12_fire_extinguisher_provided = Column(String(20), nullable=True)
    a13_area_cordoned = Column(String(20), nullable=True)
    a14_ventilation_lighting = Column(String(20), nullable=True)
 
    # =================================================
    # B. For Hot work / Entry to confined space
    # =================================================
    b1_escape_provided = Column(String(20), nullable=True)
    b2_standby_personnel = Column(String(20), nullable=True)
    b3_check_oil_gas_trapped = Column(String(20), nullable=True)
    b4_shield_against_spark = Column(String(20), nullable=True)
    b5_portable_equipment_grounded = Column(String(20), nullable=True)
    b6_standby_for_confined_space = Column(String(20), nullable=True)
 
    # =================================================
    # C. For Vehicle Entry
    # =================================================
    c1_peso_spark_elimination = Column(String(20), nullable=True)
 
    # =================================================
    # D. For Excavation works
    # =================================================
    d1_excavation_clearance_obtained = Column(String(20), nullable=True)
 
    # =================================================
    # REMARKS / HAZARDS / PPE
    # =================================================
    remarks_hazards = Column(Text, nullable=True)
    additional_requirements_precautions = Column(Text, nullable=True)
 
    # =================================================
    # AUTHORIZATION SIGNATURES
    # =================================================
    issuer_name = Column(String(150), nullable=True)
    issuer_designation = Column(String(150), nullable=True)
    issuer_signature = Column(String(255), nullable=True)
 
    receiver_role = Column(String(150), nullable=True)   # Engineer
    receiver_name = Column(String(150), nullable=True)
    receiver_signature = Column(String(255), nullable=True)
 
    # =================================================
    # ELECTRICAL PERMITS
    # =================================================
    electrical_isolation_required = Column(Boolean, nullable=True)
    electrical_energization_required = Column(Boolean, nullable=True)
 
    # =================================================
    # TOOLBOX TALK
    # =================================================
    toolbox_talk_completed = Column(Boolean, nullable=True)
 
    # =================================================
    # GAS TEST & ADDITIONAL PRECAUTIONS (SUMMARY FIELDS)
    # (Full grid can be normalized later if needed)
    # =================================================
    gas_test_from_time = Column(Time, nullable=True)
    gas_test_to_time = Column(Time, nullable=True)
    gas_test_from_date = Column(Date, nullable=True)
    gas_test_to_date = Column(Date, nullable=True)
 
    gas_hcs_percent = Column(String(50), nullable=True)
    gas_toxic_ppm = Column(String(50), nullable=True)
    gas_o2_percent = Column(String(50), nullable=True)
 
    gas_additional_precautions = Column(Text, nullable=True)
 
    gas_issuer_name = Column(String(150), nullable=True)
    gas_issuer_designation = Column(String(150), nullable=True)
    gas_issuer_signature = Column(String(255), nullable=True)
 
    gas_receiver_name = Column(String(150), nullable=True)
    gas_receiver_designation = Column(String(150), nullable=True)
    gas_receiver_signature = Column(String(255), nullable=True)
 
    # =================================================
    # CLOSURE SIGNATURES
    # =================================================
    closure_issuer_name = Column(String(150), nullable=True)
    closure_issuer_designation = Column(String(150), nullable=True)
    closure_issuer_signature = Column(String(255), nullable=True)
 
    closure_receiver_role = Column(String(150), nullable=True)
    closure_receiver_name = Column(String(150), nullable=True)
    closure_receiver_signature = Column(String(255), nullable=True)
 
    # =================================================
    # SYSTEM
    # =================================================
    status = Column(String(50), nullable=True)   # Draft / Submitted / Approved / Closed
    created_by = Column(String(100), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=True)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=True)