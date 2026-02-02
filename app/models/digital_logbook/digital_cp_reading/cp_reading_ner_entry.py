from sqlalchemy import Column, ForeignKey, Integer, String, Date, Time, DateTime
from sqlalchemy.sql import func
from app.database import Base
 
 
class CPReadingNEREntry(Base):
    __tablename__ = "cp_reading_ner_entry"
 
    cp_ner_entry_id = Column(Integer, primary_key=True)
    master_id = Column(
        Integer,
        ForeignKey("cp_reading_ner_master.cp_ner_id", ondelete="CASCADE"),
        nullable=True
    )
    sr_no = Column(Integer, nullable=True)
    entry_date = Column(Date, nullable=True)
    entry_time = Column(Time, nullable=True)
    remarks = Column(String(255), nullable=True)
 
    # -------- DKN --------
    dkn_ac_ip_v = Column(String(20), nullable=True)
    dkn_psp_ve = Column(String(20), nullable=True)
    dkn_ac_ip_amp = Column(String(20), nullable=True)
    dkn_op_dc_v = Column(String(20), nullable=True)
    dkn_op_dc_amp = Column(String(20), nullable=True)
 
    # -------- SVS --------
    svs_ac_ip_v = Column(String(20), nullable=True)
    svs_psp_ve = Column(String(20), nullable=True)
    svs_ac_ip_amp = Column(String(20), nullable=True)
    svs_op_dc_v = Column(String(20), nullable=True)
    svs_op_dc_amp = Column(String(20), nullable=True)
 
    # -------- IP STN --------
    ip_stn_ac_ip_v = Column(String(20), nullable=True)
    ip_stn_psp_ve = Column(String(20), nullable=True)
    ip_stn_ac_ip_amp = Column(String(20), nullable=True)
    ip_stn_op_dc_v = Column(String(20), nullable=True)
    ip_stn_op_dc_amp = Column(String(20), nullable=True)
 
    # -------- SV-9 --------
    sv9_ac_ip_v = Column(String(20), nullable=True)
    sv9_psp_ve = Column(String(20), nullable=True)
    sv9_ac_ip_amp = Column(String(20), nullable=True)
    sv9_op_dc_v = Column(String(20), nullable=True)
    sv9_op_dc_amp = Column(String(20), nullable=True)
 
    # -------- SV-10 --------
    sv10_ac_ip_v = Column(String(20), nullable=True)
    sv10_psp_ve = Column(String(20), nullable=True)
    sv10_ac_ip_amp = Column(String(20), nullable=True)
    sv10_op_dc_v = Column(String(20), nullable=True)
    sv10_op_dc_amp = Column(String(20), nullable=True)
 
    created_at = Column(DateTime, server_default=func.now(), nullable=True)
    created_by = Column(Integer, nullable=True)
    updated_at = Column(DateTime,nullable=True)
    updated_by = Column(Integer, nullable=True)