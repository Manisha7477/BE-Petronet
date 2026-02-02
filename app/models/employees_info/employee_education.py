from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from app.database import Base
from datetime import datetime
 
 
class UserEducation(Base):
    __tablename__ = "user_education"
 
    education_id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.user_id", ondelete="CASCADE"), nullable=False)
 
    qualification = Column(String, nullable=True)
    year_of_completion = Column(Integer, nullable=True)
    education_document = Column(String, nullable=True)
    status = Column(String, nullable=True)   # <-- Added field

    created_at = Column(DateTime, default=datetime.utcnow)
 
    user = relationship("User", back_populates="educations")
