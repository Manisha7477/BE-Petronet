from sqlalchemy import Column, Integer, String, Time, DateTime

from sqlalchemy.sql import func

from app.database import Base
 
 
class DknDigitalLogBookEntryHistory(Base):

    __tablename__ = "dkn_digital_logbook_entry_history"
 
    history_id = Column(Integer, primary_key=True, autoincrement=True)
 
    dkn_entry_id = Column(Integer, nullable=True)     # ENTRY TABLE PK

    logbook_id = Column(Integer, nullable=True)   # MASTER TABLE PK
 
    entry_time = Column(Time, nullable=True)

    location = Column(String(100), nullable=True)

 
    hsn = Column(String(50), nullable=True)

    ner = Column(String(50), nullable=True)

    mlr = Column(String(50), nullable=True)

    svb = Column(String(50), nullable=True)

    ip1 = Column(String(50), nullable=True)

    sv9 = Column(String(50), nullable=True)

    sv10 = Column(String(50), nullable=True)
 
    created_at = Column(DateTime, server_default=func.now(), nullable=True)
    created_by = Column(Integer, nullable=True)
    updated_at = Column(DateTime,nullable=True)
    updated_by = Column(Integer, nullable=True)