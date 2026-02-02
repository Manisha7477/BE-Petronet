from sqlalchemy import Column, Integer, String, Date, Time, DateTime
from sqlalchemy.ext.declarative import declarative_base
from datetime import datetime
 
Base = declarative_base()
 
class NPTReportMaster(Base):
    __tablename__ = "npt_report_master"
 
    npt_id = Column(Integer, primary_key=True, autoincrement=True)
 
    # ----------------------------
    # LOGBOOK HEADER
    # ----------------------------
    station = Column(String(100), nullable=True)            # Hassan
    station_in_charge = Column(String(100), nullable=True) # Rajesh Kumar
    shift = Column(String(50), nullable=True)               # Shift A
    start_time = Column(Time, nullable=True)                # 04:13
    logbook_date = Column(Date, nullable=True)              # 28-12-2025
 
    # ----------------------------
    # SYSTEM
    # ----------------------------
    created_by = Column(String(100), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=True)
    updated_at = Column(
        DateTime,
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
        nullable=True
    )