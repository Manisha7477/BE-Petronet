from sqlalchemy import Column, Integer, String, Date, Time, DateTime, func
from sqlalchemy.ext.declarative import declarative_base
from datetime import datetime
 
Base = declarative_base()
 
class ProductDispatchCategory(Base):
    __tablename__ = "product_dispatch_category_master_history"
 
    history_id = Column(Integer, primary_key=True, autoincrement=True)
    p_dispatch_id = Column(Integer, nullable=True)
    # ----------------------------
    # ERV LOG BOOK HEADER FIELDS
    # ----------------------------
    station = Column(String(100), nullable=True)            # Mangalore
    station_in_charge = Column(String(100), nullable=True) # Rajesh Kumar
    shift = Column(String(50), nullable=True)               # Shift A
    start_time = Column(Time, nullable=True)                # 04:13
    logbook_date = Column(Date, nullable=True)              # 28-12-2025
 

    created_at = Column(DateTime, server_default=func.now(), nullable=True)
    created_by = Column(Integer, nullable=True)
    updated_at = Column(DateTime,nullable=True)
    updated_by = Column(Integer, nullable=True)