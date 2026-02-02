from sqlalchemy import Column, Integer, String, Date, ForeignKey
from sqlalchemy.orm import relationship
from app.database import Base


class EmployeeFamily(Base):
    __tablename__ = "employee_family"

    ef_id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.user_id"), nullable=False)

    # FIX: rename column — cannot use name 'relationship'
    relation = Column(String, nullable=True)

    full_name = Column(String, nullable=True)
    dob = Column(Date, nullable=True)
    document = Column(String, nullable=True)
    gender = Column(String, nullable=True)
    place_of_birth = Column(String, nullable=True)
    date_of_marriage = Column(Date, nullable=True)
    status = Column(String, nullable=True)   # <-- Added field

    # Correct relationship
    user = relationship("User", back_populates="family_members")
