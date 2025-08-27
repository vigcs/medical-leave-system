from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.models.user import User, UserRole
from app.models.student import Student
from app.models.faculty import Faculty
from app.utils.auth_utils import get_current_user, hash_password

router = APIRouter(prefix="/dba", tags=["DBA"])


def ensure_dba(current_user: User):
    if current_user.role != "dba":
        raise HTTPException(status_code=403, detail="Not authorized")


@router.get("/users")
def list_users(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """DBA fetches all users with roles."""
    ensure_dba(current_user)

    users = db.query(User).all()
    return [{"id": u.id, "username": u.username, "role": u.role} for u in users]


@router.post("/add_user")
def add_user(
    username: str,
    password: str,
    role: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    # Only DBA can add users
    if current_user.role != "dba":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized")

    # Check if username already exists
    if db.query(User).filter(User.username == username).first():
        raise HTTPException(status_code=400, detail="User already exists")
    
    if role.lower() not in [r.value for r in UserRole]:
        raise HTTPException(status_code=400, detail=f"Invalid role. Must be one of {[r.value for r in UserRole]}")

    new_user = User(
        username=username,
        password_hash=hash_password(password),
        role=role.lower()
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return {"id": new_user.id, "username": new_user.username, "role": new_user.role}


@router.post("/assign_student/{student_id}/faculty/{faculty_id}")
def assign_student_to_faculty(
    student_id: int,
    faculty_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Assign a student to a faculty advisor."""
    ensure_dba(current_user)

    student = db.query(Student).filter(Student.id == student_id).first()
    faculty = db.query(Faculty).filter(Faculty.id == faculty_id).first()

    if not student:
        raise HTTPException(status_code=404, detail="Student not found")
    if not faculty:
        raise HTTPException(status_code=404, detail="Faculty not found")

    student.faculty_id = faculty.id
    db.commit()
    db.refresh(student)

    return {"message": "Student assigned to faculty", "student_id": student.id, "faculty_id": faculty.id}


@router.delete("/users/{user_id}")
def delete_user(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """DBA deletes a user (and role-specific data)."""
    ensure_dba(current_user)

    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    db.delete(user)
    db.commit()

    return {"message": "User deleted successfully"}
