from fastapi import APIRouter, Depends, UploadFile, File, HTTPException
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.utils.file_utils import save_encrypted
from datetime import datetime
from fastapi.responses import FileResponse
from app.utils.file_utils import load_decrypted, stream_file
from app.models.user import User
from app.models.student import Student
from app.models.faculty import Faculty
from app.models.form import MedicalForm
from app.utils.auth_utils import get_current_user

router = APIRouter()
@router.get("/profile")
def get_student_profile(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Return student profile details.
    """
    # Check role
    if current_user.role != "student":
        raise HTTPException(status_code=403, detail="Not a student account")

    # Fetch student row
    student = db.query(Student).filter(Student.user_id == current_user.id).first()
    if not student:
        raise HTTPException(status_code=404, detail="Student profile not found")

    # Get advisor info
    faculty = db.query(Faculty).filter(Faculty.id == student.faculty_id).first()

    return {
        "id": student.id,
        "username": current_user.username,
        "class": student.class_,
        "semester": student.semester,
        "address": student.address,
        "dob": student.dob,
        "day_scholar": student.day_scholar,
        "faculty_advisor": {
            "id": faculty.id if faculty else None,
            "user_id": faculty.user_id if faculty else None,
        },
    }



@router.post("/upload-form")
def upload_medical_form(
    student_id: int,
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    """
    Upload a medical leave form (PDF). Will be encrypted + stored.
    """
    try:
        # Save + encrypt file
        file_path = save_encrypted(file)

        # Create DB entry
        new_form = MedicalForm(
            student_id=student_id,
            file_path=file_path,
            status="pending",
            created_at=datetime.utcnow()
        )
        db.add(new_form)
        db.commit()
        db.refresh(new_form)

        return {"form_id": new_form.id, "filename": file.filename, "status": "uploaded"}

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/forms")
def list_my_forms(student_id: int, db: Session = Depends(get_db)):
    """
    List all forms uploaded by the student with status.
    """
    forms = db.query(MedicalForm).filter(MedicalForm.student_id == student_id).all()
    return [
        {"id": f.id, "file_path": f.file_path, "status": f.status, "created_at": f.created_at}
        for f in forms
    ]


@router.get("/forms/{form_id}")
def get_form_details(form_id: int, db: Session = Depends(get_db)):
    """
    Get details of a specific form.
    """
    form = db.query(MedicalForm).filter(MedicalForm.id == form_id).first()
    if not form:
        raise HTTPException(status_code=404, detail="Form not found")
    return {
        "id": form.id,
        "student_id": form.student_id,
        "file_path": form.file_path,
        "status": form.status,
        "created_at": form.created_at,
    }

# # --- Download form ---
# @router.get("/forms/{form_id}/download")
# def download_form(form_id: int, db: Session = Depends(get_db)):
#     """
#     Download and decrypt the uploaded medical form.
#     """
#     form = db.query(Form).filter(Form.id == form_id).first()
#     if not form:
#         raise HTTPException(status_code=404, detail="Form not found")

#     try:
#         # Temporary decrypted path
#         decrypted_path = os.path.join("uploads", f"decrypted_{form.id}.pdf")

#         # Decrypt into temp file
#         decrypt_file(form.file_path, decrypted_path)

#         # Send file as response
#         return FileResponse(
#             decrypted_path,
#             media_type="application/pdf",
#             filename=f"medical_form_{form.id}.pdf",
#         )
#     except Exception as e:
#         raise HTTPException(status_code=500, detail=str(e))
    

@router.get("/forms/{form_id}/download")
def download_form(form_id: int, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    form = db.query(MedicalForm).filter(
        MedicalForm.id == form_id,
        MedicalForm.student_id == current_user.id
    ).first()
    if not form:
        raise HTTPException(status_code=404, detail="Form not found")

    return stream_file(form.file_path, f"medical_form_{form_id}.pdf")