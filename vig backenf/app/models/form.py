from sqlalchemy import Column, Integer, String, Boolean, ForeignKey, DateTime, func
from sqlalchemy.orm import relationship
from app.core.database import Base


class MedicalForm(Base):
    __tablename__ = "medical_forms"

    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("students.id", ondelete="CASCADE"), nullable=False)
    file_path = Column(String, nullable=False)  # encrypted file storage path
    status = Column(String, default="submitted")  # submitted / approved / rejected
    advisor_approved = Column(Boolean, default=False)
    dean_approved = Column(Boolean, default=False)
    submitted_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    student = relationship("Student", back_populates="forms")
