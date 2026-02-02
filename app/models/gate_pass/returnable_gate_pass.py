from sqlalchemy import Column, Integer, String, DateTime, ForeignKey

from sqlalchemy.orm import relationship

from datetime import datetime

from app.database import Base
 
class ReturnableGatePass(Base):

    __tablename__ = "returnable_gate_pass"
 
    returnable_id = Column(Integer, primary_key=True, index=True)
    
    returnable_gate_pass_no = Column(String(50), nullable=False, unique=True)

    outward_id = Column(Integer, ForeignKey("outward_gate_pass.id", ondelete="CASCADE"), nullable=False)
 
    # Only return-specific fields

    approved_by = Column(String(100), nullable=False)

    date_time = Column(DateTime, nullable=False, default=datetime.utcnow)
    
    status = Column(String(50), nullable=False, default="pending")

    created_by = Column(String(100), nullable=False)

    updated_by = Column(String(100), nullable=False)

    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)

    updated_at = Column(DateTime, onupdate=datetime.utcnow, nullable=False)
 
    # Relationships

    returnable_passes = relationship(
            "ReturnableGatePass",
            back_populates="outward_gate_pass",
            cascade="all, delete-orphan"
        )

    outward_gate_pass = relationship("OutwardGatePass", back_populates="returnable_passes")

    materials = relationship("ReturnableMaterialDetail", back_populates="returnable_gate_pass", cascade="all, delete-orphan")

    photos = relationship("ReturnableGatePassPhoto", back_populates="returnable_gate_pass", cascade="all, delete-orphan")
 
    def __repr__(self):

        return f"<ReturnableGatePass(id={self.id}, returnable_no='{self.returnable_gate_pass_no}', outward_id={self.outward_id})>"

