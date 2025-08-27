from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.models.user import User
from app.models.student import Student
from app.models.faculty import Faculty
from app.models.form import MedicalForm
from app.utils.auth_utils import get_current_user
from app.utils.file_utils import stream_file

router = APIRouter(prefix="/dean", tags=["Dean"])


@router.get("/forms/pending")
def get_pending_forms(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Dean fetches all forms that are advisor-approved but not dean-approved yet.
    """
    if current_user.role != "dean":
        raise HTTPException(status_code=403, detail="Not authorized")

    forms = (
        db.query(MedicalForm)
        .filter(MedicalForm.advisor_approved == True, MedicalForm.dean_approved == False)
        .all()
    )

    return [
        {
            "id": f.id,
            "student": f.student.user.username,
            "class": f.student.class_,
            "semester": f.student.semester,
            "status": f.status,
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
    Dean approves a medical form after advisor approval.
    """
    if current_user.role != "dean":
        raise HTTPException(status_code=403, detail="Not authorized")

    form = db.query(MedicalForm).filter(MedicalForm.id == form_id).first()
    if not form:
        raise HTTPException(status_code=404, detail="Form not found")

    if not form.advisor_approved:
        raise HTTPException(status_code=400, detail="Advisor must approve first")

    form.dean_approved = True
    form.status = "dean_approved"
    db.commit()
    db.refresh(form)

    return {"message": "Form approved by dean", "form_id": form.id, "status": form.status}


@router.get("/students")
def get_all_students(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Dean fetches all students along with their advisors.
    """
    if current_user.role != "dean":
        raise HTTPException(status_code=403, detail="Not authorized")

    students = db.query(Student).all()

    return [
        {
            "id": s.id,
            "username": s.user.username,
            "class": s.class_,
            "semester": s.semester,
            "advisor": s.faculty.user.username if s.faculty else None,
        }
        for s in students
    ]


@router.get("/pending")
def get_pending_forms(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Dean sees all forms approved by advisor but not yet by Dean"""
    if current_user.role != "dean":
        raise HTTPException(status_code=403, detail="Not a dean account")

    forms = (
        db.query(MedicalForm)
        .filter(MedicalForm.advisor_approved == True, MedicalForm.dean_approved == False)
        .all()
    )

    return [
        {
            "id": f.id,
            "student_id": f.student_id,
            "status": f.status,
            "submitted_at": f.submitted_at,
        }
        for f in forms
    ]


@router.post("/approve/{form_id}")
def approve_form(
    form_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Dean approves a medical form already approved by advisor"""
    if current_user.role != "dean":
        raise HTTPException(status_code=403, detail="Not a dean account")

    form = db.query(MedicalForm).filter(MedicalForm.id == form_id).first()
    if not form:
        raise HTTPException(status_code=404, detail="Form not found")

    if not form.advisor_approved:
        raise HTTPException(status_code=400, detail="Form not approved by advisor yet")

    form.dean_approved = True
    form.status = "approved"
    db.commit()
    db.refresh(form)

    return {"message": "Form approved by Dean", "form_id": form.id}


@router.get("/faculties")
def list_faculties(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Dean can view all faculty and the students under them"""
    if current_user.role != "dean":
        raise HTTPException(status_code=403, detail="Not a dean account")

    faculties = db.query(Faculty).all()

    result = []
    for fac in faculties:
        fac_user = db.query(User).filter(User.id == fac.user_id).first()
        students = db.query(Student).filter(Student.faculty_id == fac.id).all()

        result.append({
            "faculty_id": fac.id,
            "faculty_username": fac_user.username if fac_user else None,
            "students": [
                {
                    "id": s.id,
                    "class": s.class_,
                    "semester": s.semester,
                    "username": db.query(User).filter(User.id == s.user_id).first().username
                }
                for s in students
            ]
        })

    return result


@router.get("/forms/{form_id}/download")
def dean_download_form(
    form_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    # Ensure current user is dean
    if current_user.role != "dean":
        raise HTTPException(status_code=403, detail="Not authorized")

    # Dean can access any form under their faculty
    form = (
        db.query(MedicalForm)
        .join(Student, MedicalForm.student_id == Student.id)
        .join(Faculty, Student.faculty_id == Faculty.id)
        .filter(MedicalForm.id == form_id, Faculty.dean_id == current_user.id)
        .first()
    )
    if not form:
        raise HTTPException(status_code=404, detail="Form not found or not authorized")

    return stream_file(form.file_path, f"student_form_{form_id}.pdf")