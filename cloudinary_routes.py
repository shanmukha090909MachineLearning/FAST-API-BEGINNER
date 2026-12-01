from fastapi import APIRouter, UploadFile, File, HTTPException
# Load Cloudinary configuration
import cloudinary_config
# Import Cloudinary uploader
import cloudinary.uploader

from fastapi import Depends
from sqlalchemy.orm import Session
import models
from database import get_db
from datetime import datetime


from auth_dependencies import (
    get_current_user,
    roles_required
)




MAX_FILE_SIZE = 5 * 1024 * 1024


def validate_file_size(file: UploadFile):

    file.file.seek(0, 2)

    file_size = file.file.tell()

    file.file.seek(0)

    if file_size > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=413,
            detail="File size must not exceed 5 MB"
        )



def validate_document_type(file: UploadFile):

    allowed_types = [
        "application/pdf",
        "image/jpeg",
        "image/png",
        "image/webp"
    ]

    if file.content_type not in allowed_types:
        raise HTTPException(
            status_code=400,
            detail="Only PDF, JPG, JPEG, PNG and WEBP files are allowed"
        )















router = APIRouter(
    prefix="/media",
    tags=["Media Upload"]
)


@router.post("/upload-image")
def upload_image(file: UploadFile = File(...)):


    #validate file size
    validate_file_size(file)

    # Validate image format
    allowed_types = [
        "image/jpeg",
        "image/png",
        "image/webp"
    ]

    if file.content_type not in allowed_types:
        raise HTTPException(
            status_code=400,
            detail="Only JPG, PNG and WEBP images are allowed"
        )

    # Upload image to Cloudinary
    result = cloudinary.uploader.upload(
        file.file,
        folder="student_management/profile_pictures",
        resource_type="image"
    )

    return {
        "message": "Image uploaded successfully!",
        "filename": file.filename,
        "image_url": result["secure_url"],
        "public_id": result["public_id"]
    }



@router.post("/students/{student_id}/profile-picture")
def upload_student_profile_picture(
    student_id: int,
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):

    #validate file size
    validate_file_size(file)




    # Step 1: Find the student
    student = db.query(models.Student).filter(
        models.Student.id == student_id
    ).first()

    if not student:
        raise HTTPException(
            status_code=404,
            detail="Student not found"
        )

    # Step 2: Validate image format
    allowed_types = [
        "image/jpeg",
        "image/png",
        "image/webp"
    ]

    if file.content_type not in allowed_types:
        raise HTTPException(
            status_code=400,
            detail="Only JPG, PNG and WEBP images are allowed"
        )

    # Step 3: Upload image to Cloudinary
    try:
        result = cloudinary.uploader.upload(
            file.file,
            folder="student_management/profile_pictures",
            public_id=f"student_{student_id}_profile",
            overwrite=True,
            resource_type="image"
        )

        # Step 4: Save image URL in PostgreSQL
        student.profile_picture_url = result["secure_url"]

        db.commit()
        db.refresh(student)

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Image upload or database update failed"
        )

    return {
        "message": "Student profile picture updated successfully",
        "student_id": student.id,
        "student_name": student.first_name,
        "profile_picture_url": student.profile_picture_url
    }


@router.post("/students/{student_id}/documents")
def upload_student_document(
    student_id: int,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: models.User = Depends(
        roles_required(["admin", "student"])
    )
):
    # Step 1: Find the requested student
    student = db.query(models.Student).filter(
        models.Student.id == student_id
    ).first()

    if not student:
        raise HTTPException(
            status_code=404,
            detail="Student not found"
        )

    # Step 2: Verify student ownership
    if current_user.role == "student":
        if student.user_id != current_user.id:
            raise HTTPException(
                status_code=403,
                detail="You cannot upload documents for another student"
            )

   
    # Step 3: Validate file size
    validate_file_size(file)

    # Step 4: Validate document format
    validate_document_type(file)


        # Step 5: Upload document to Cloudinary
    try:
        result = cloudinary.uploader.upload(
            file.file,
            folder="student_management/documents",
            resource_type="raw",
            type="authenticated"
        )

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Document upload to Cloudinary failed"
        )





        # Step 6: Create document database record
    new_document = models.StudentDocument(
        student_id=student.id,
        document_name=file.filename,
        file_type=file.content_type,
        file_url=result["secure_url"],
        public_id=result["public_id"]
    )

    #shanmukh

    try:
        db.add(new_document)
        db.commit()
        db.refresh(new_document)

    except Exception:
        db.rollback()

        try:
            cloudinary.uploader.destroy(
                result["public_id"],
                resource_type="raw",
                type="authenticated"
            )
        except Exception:
            pass

        raise HTTPException(
            status_code=500,
            detail="Document database save failed"
        )

    # Step 7: Return upload confirmation
    return {
    "message": "Student document uploaded successfully",
    "document_id": new_document.id,
    "student_id": student.id,
    "document_name": new_document.document_name,
    "file_type": new_document.file_type,
    "uploaded_at": new_document.uploaded_at
}

