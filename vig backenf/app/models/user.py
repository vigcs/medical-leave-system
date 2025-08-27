from sqlalchemy import Column, Integer, String, Boolean, Enum
from app.core.database import Base
import enum


class UserRole(str, enum.Enum):
    student = "student"
    advisor = "advisor"
    dean = "dean"
    dba = "dba"


class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    password_hash = Column(String, nullable=False)
    username = Column(String, nullable=False)
    role = Column(Enum(UserRole), nullable=False, default=UserRole.student)
