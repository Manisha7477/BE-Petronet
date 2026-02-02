from sqlalchemy import (
    Column, Integer, String, Date, Time, DateTime, Numeric, Text
)
from sqlalchemy.sql import func
from app.database import Base
 
 
class SecurityGuardReport(Base):
    __tablename__ = "security_guard_report"
 
    security_guard_id = Column(Integer, primary_key=True)
 
    # =========================
    # HEADER (MASTER FIELDS)
    # =========================
    station_name = Column(String(100), nullable=True)
    station_incharge_name = Column(String(150), nullable=True)
    shift_code = Column(String(20), nullable=True)
    shift_start_time = Column(Time, nullable=True)
    log_date = Column(Date, nullable=True)
    document_number = Column(String(100), nullable=True)
    status = Column(String(50), nullable=True)
 
    # =========================
    # ENTRY / GRID DATA
    # =========================
    location_name = Column(String(100), nullable=True)
    guard_shift = Column(String(10), nullable=True)   # I / II / III / G
    security_guard_name = Column(String(150), nullable=True)
 
    duty_start_time = Column(Time, nullable=True)
    duty_end_time = Column(Time, nullable=True)
 
    battery_cp_volt = Column(Numeric(10, 4), nullable=True)
    battery_tel_volt = Column(Numeric(10, 4), nullable=True)
 
    power_status = Column(String(50), nullable=True)
    report_details = Column(Text, nullable=True)
    officer_initials = Column(String(50), nullable=True)
 
    # =========================
    # FOOTER
    # =========================
    critical_report = Column(Text, nullable=True)
 
    shift_a_signature = Column(String(255), nullable=True)
    shift_a_name = Column(String(100), nullable=True)
 
    shift_b_signature = Column(String(255), nullable=True)
    shift_b_name = Column(String(100), nullable=True)
 
    shift_c_signature = Column(String(255), nullable=True)
    shift_c_name = Column(String(100), nullable=True)
 
    station_incharge_signature = Column(String(255), nullable=True)
    station_incharge_signed_name = Column(String(100), nullable=True)
    
    # =========================
    # AUDIT
    # =========================
    created_at = Column(DateTime, server_default=func.now(), nullable=True)
    created_by = Column(Integer, nullable=True)
    updated_at = Column(DateTime,nullable=True)
    updated_by = Column(Integer, nullable=True)