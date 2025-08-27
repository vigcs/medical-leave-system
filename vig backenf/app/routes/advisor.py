from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.models.user import User
from app.models.faculty import Faculty
from app.models.student import Student
from app.models.form import MedicalForm
from app.utils.file_utils import stream_file
from app.utils.auth_utils import get_current_user

router = APIRouter(prefix="/advisor", tags=["Advisor"])

@router.get("/profile")
def get_faculty_profile(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Return faculty profile and their advisee list"""
    if current_user.role != "faculty":
        raise HTTPException(status_code=403, detail="Not a faculty account")

    faculty = db.query(Faculty).filter(Faculty.user_id == current_user.id).first()
    if not faculty:
        raise HTTPException(status_code=404, detail="Faculty profile not found")

    students = db.query(Student).filter(Student.faculty_id == faculty.id).all()

    return {
        "id": faculty.id,
        "username": current_user.username,
        "students": [
            {
                "id": s.id,
                "class": s.class_,
                "semester": s.semester,
                "username": db.query(User).filter(User.id == s.user_id).first().username
            }
            for s in students
        ]
    }

@router.get("/students")
def get_my_students(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Fetch all students under this advisor.
    """
    if current_user.role != "faculty":
        raise HTTPException(status_code=403, detail="Not authorized")

    # Get faculty entry
    faculty = db.query(Faculty).filter(Faculty.user_id == current_user.id).first()
    if not faculty:
        raise HTTPException(status_code=404, detail="Faculty profile not found")

    # Get all students assigned to this advisor
    students = db.query(Student).filter(Student.faculty_id == faculty.id).all()

    return [
        {
            "id": s.id,
            "username": s.user.username,
            "class": s.class_,
            "semester": s.semester,
        }
        for s in students
    ]


@router.get("/students/{student_id}/forms")
def get_student_forms(
    student_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Fetch medical forms of a student (only if advisor owns them).
    """
    if current_user.role != "faculty":
        raise HTTPException(status_code=403, detail="Not authorized")

    faculty = db.query(Faculty).filter(Faculty.user_id == current_user.id).first()
    student = db.query(Student).filter(Student.id == student_id).first()

    if not student or student.faculty_id != faculty.id:
        raise HTTPException(status_code=403, detail="Not your student")

    forms = db.query(MedicalForm).filter(MedicalForm.student_id == student.id).all()

    return [
        {
            "id": f.id,
            "status": f.status,
            "advisor_approved": f.advisor_approved,
            "dean_approved": f.dean_approved,
            "submitted_at": f.submitted_at,
        }
        for f in forms
    ]


@router.post("/forms/{form_id}/approve")
def approve_form(
    form_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Advisor approves a medical form.
    """
    if current_user.role != "faculty":
        raise HTTPException(status_code=403, detail="Not authorized")

    faculty = db.query(Faculty).filter(Faculty.user_id == current_user.id).first()
    form = db.query(MedicalForm).filter(MedicalForm.id == form_id).first()

    if not form:
        raise HTTPException(status_code=404, detail="Form not found")

    student = db.query(Student).filter(Student.id == form.student_id).first()
    if student.faculty_id != faculty.id:
        raise HTTPException(status_code=403, detail="You can only approve your own student’s forms")

    # Update approval
    form.advisor_approved = True
    form.status = "advisor_approved"
    db.commit()
    db.refresh(form)

    return {"message": "Form approved by advisor", "form_id": form.id, "status": form.status}


@router.get("/forms/{form_id}/download")
def advisor_download_form(
    form_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    # Ensure current user is advisor
    if current_user.role != "advisor":
        raise HTTPException(status_code=403, detail="Not authorized")

    # Fetch form only if belongs to advisor's student
    form = (
        db.query(MedicalForm)
        .join(Student, MedicalForm.student_id == Student.id)
        .filter(MedicalForm.id == form_id, Student.advisor_id == current_user.id)
        .first()
    )
    if not form:
        raise HTTPException(status_code=404, detail="Form not found or not authorized")

    return stream_file(form.file_path, f"student_form_{form_id}.pdf")