from sqlalchemy import Column, Integer, String, Float, Date, DateTime, ForeignKey, func
from sqlalchemy.ext.declarative import declarative_base
from datetime import datetime
 
Base = declarative_base()
 
class ProductDispatchShutdownLog(Base):
    __tablename__ = "product_dispatch_shutdown_log"
 
    p_dispatch_shutdown_id = Column(Integer, primary_key=True, autoincrement=True)
 
    # ----------------------------
    # FK TO MASTER
    # ----------------------------
    category_master_id = Column(Integer, ForeignKey("product_dispatch_category_master.p_dispatch_id"), nullable=True)
 
    # ----------------------------
    # BASIC
    # ----------------------------
    log_date = Column(Date, nullable=True)
 
    # =================================================
    # SHIFT V
    # =================================================
    shift_v_from = Column(Float, nullable=True)
    shift_v_to = Column(Float, nullable=True)
    shift_v_sub_total = Column(Float, nullable=True)
 
    # =================================================
    # SHIFT W
    # =================================================
    shift_w_from = Column(Float, nullable=True)
    shift_w_to = Column(Float, nullable=True)
    shift_w_sub_total = Column(Float, nullable=True)
 
    # =================================================
    # SHIFT C
    # =================================================
    shift_c_from = Column(Float, nullable=True)
    shift_c_to = Column(Float, nullable=True)
    shift_c_sub_total = Column(Float, nullable=True)
 
    # =================================================
    # SUMMARY
    # =================================================
    total = Column(Float, nullable=True)
    previous = Column(Float, nullable=True)
    sd_hours = Column(Float, nullable=True)
    cumulative = Column(Float, nullable=True)
    reason_remarks = Column(String(255), nullable=True)
 
    # ----------------------------
    # SYSTEM
    # ----------------------------
    created_at = Column(DateTime, server_default=func.now(), nullable=True)
    created_by = Column(Integer, nullable=True)
    updated_at = Column(DateTime,nullable=True)
    updated_by = Column(Integer, nullable=True)