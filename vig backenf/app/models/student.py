from sqlalchemy import Column, Integer, String, Boolean, Date, ForeignKey
from sqlalchemy.orm import relationship
from app.core.database import Base


class Student(Base):
    __tablename__ = "students"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False)
    faculty_id = Column(Integer, ForeignKey("faculties.id", ondelete="SET NULL"), nullable=True)
    clazz = Column(String, nullable=True)  # e.g., "CSE-A"
    semester = Column(Integer, nullable=True)
    address = Column(String, nullable=True)
    dob = Column(Date, nullable=True)
    day_scholar = Column(Boolean, default=True)

    # Relationships
    user = relationship("User", backref="student", uselist=False)
    faculty = relationship("Faculty", back_populates="students")
    forms = relationship("MedicalForm", back_populates="student", cascade="all, delete-orphan")
