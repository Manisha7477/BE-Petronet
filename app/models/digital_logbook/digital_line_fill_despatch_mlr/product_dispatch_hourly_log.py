from sqlalchemy import Column, Integer, String, Float, Date, Time, DateTime, ForeignKey, func
from sqlalchemy.ext.declarative import declarative_base
from datetime import datetime
 
Base = declarative_base()
 
class ProductDispatchHourlyLog(Base):
    __tablename__ = "product_dispatch_hourly_log"
 
    p_dispatch_hour_id = Column(Integer, primary_key=True, autoincrement=True)
 
    # ----------------------------
    # FK TO MASTER (CATEGORY)
    # ----------------------------
    category_master_id = Column(Integer, ForeignKey("product_dispatch_category_master.p_dispatch_id"), nullable=True)
 
    # ----------------------------
    # BASIC
    # ----------------------------
    log_date = Column(Date, nullable=True)
    log_time = Column(Time, nullable=True)
 
    # =========================================================
    # MANGALORE PUMPING DETAILS
    # =========================================================
    mangalore_pres = Column(Float, nullable=True)
    mangalore_tnk = Column(Float, nullable=True)
    mangalore_suc = Column(Float, nullable=True)
    mangalore_vol = Column(Float, nullable=True)
 
    mangalore_cur = Column(Float, nullable=True)
    mangalore_den = Column(Float, nullable=True)
    mangalore_tmp = Column(Float, nullable=True)
    mangalore_flw = Column(Float, nullable=True)
 
    # =========================================================
    # NADIYA
    # =========================================================
    nadiya_pres = Column(Float, nullable=True)
    nadiya_vlv = Column(Float, nullable=True)
    nadiya_mat = Column(Float, nullable=True)
    nadiya_flw = Column(Float, nullable=True)
 
    # =========================================================
    # HASSAN HBS
    # =========================================================
    hassan_pres = Column(Float, nullable=True)
    hassan_bat = Column(Float, nullable=True)
    hassan_mat = Column(Float, nullable=True)
    hassan_qty = Column(Float, nullable=True)
 
    hassan_den = Column(Float, nullable=True)
    hassan_frm = Column(Float, nullable=True)
    hassan_flw = Column(Float, nullable=True)
 
    # =========================================================
    # BANGALORE HBS
    # =========================================================
    bangalore_pres = Column(Float, nullable=True)
    bangalore_bat = Column(Float, nullable=True)
    bangalore_mat = Column(Float, nullable=True)
    bangalore_frm = Column(Float, nullable=True)
 
    bangalore_to = Column(Float, nullable=True)
    bangalore_flw = Column(Float, nullable=True)
    bangalore_tnk = Column(Float, nullable=True)
 
    # ----------------------------
    # SYSTEM
    # ----------------------------
    created_at = Column(DateTime, server_default=func.now(), nullable=True)
    created_by = Column(Integer, nullable=True)
    updated_at = Column(DateTime,nullable=True)
    updated_by = Column(Integer, nullable=True)