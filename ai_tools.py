
from sqlalchemy.orm import Session
import models
import crud


def get_my_profile(db, user_id, role):

    if role == "student":
        user = db.query(models.Student).filter(
            models.Student.user_id == user_id
        ).first()

        if not user:
            return None

        return {
            "role": "student",
            "first_name": user.first_name,
            "last_name": user.last_name,
            "admission_number": user.admission_number,
            "email": user.email,
            "status": user.status,
            "course_id": user.course_id,
            "course_name": user.course.name if user.course else None 
        }

    elif role == "staff":
        user = db.query(models.Staff).filter(
            models.Staff.user_id == user_id
        ).first()

        if not user:
            return None

        return {
            "role": "staff",
            "first_name": user.first_name,
            "last_name": user.last_name,
            "employee_number": user.employee_number,
            "email": user.email,
            "designation": user.designation,
            "department_id": user.department_id
        }

    elif role == "admin":
        user = db.query(models.User).filter(
            models.User.id == user_id
        ).first()

        if not user:
            return None

        return {
            "role": "admin",
            "username": user.username,
            "email": user.email,
            "is_active": user.is_active
        }

    return None



def get_all_students(db):
    students = db.query(models.Student).all()

    return [
        {
            "id": student.id,
            "admission_number": student.admission_number,
            "first_name": student.first_name,
            "last_name": student.last_name,
            "email": student.email,
            "phone": student.phone,
            "gender": student.gender,
            "date_of_birth": student.date_of_birth,
            "admission_year": student.admission_year,
            "address": student.address,
            "status": student.status,
            "course_id": student.course_id,
            "course_name": (
                student.course.name if student.course else None
            )
        }
        for student in students
    ]



def get_student_by_id(db, student_id: int):
    student = db.query(models.Student).filter(
        models.Student.id == student_id
    ).first()

    if not student:
        return None

    return {
        "id": student.id,
        "admission_number": student.admission_number,
        "first_name": student.first_name,
        "last_name": student.last_name,
        "email": student.email,
        "phone": student.phone,
        "gender": student.gender,
        "date_of_birth": student.date_of_birth,
        "admission_year": student.admission_year,
        "address": student.address,
        "status": student.status,
        "course_id": student.course_id,
        "course_name": (
            student.course.name if student.course else None
        )
    }






def get_all_staff(db):
    staff_members = db.query(models.Staff).all()

    return [
        {
            "id": staff.id,
            "employee_number": staff.employee_number,
            "first_name": staff.first_name,
            "last_name": staff.last_name,
            "email": staff.email,
            "phone": staff.phone,
            "designation": staff.designation,
            "department_id": staff.department_id
        }
        for staff in staff_members
    ]


def get_staff_by_employee_number(db, employee_number: str):

    staff = db.query(models.Staff).filter(
        models.Staff.employee_number == employee_number
    ).first()

    if not staff:
        return None

    return {
        "id": staff.id,
        "employee_number": staff.employee_number,
        "first_name": staff.first_name,
        "last_name": staff.last_name,
        "email": staff.email,
        "phone": staff.phone,
        "designation": staff.designation,
        "department_id": staff.department_id
    }



def get_all_departments(db):
    departments = db.query(models.Department).all()

    return [
        {
            "id": department.id,
            "name": department.name,
            "code":department.code,
            "description": department.description
        }
        for department in departments
    ]








def get_department_by_code(db, department_code: str):

    department = db.query(models.Department).filter(
        models.Department.code == department_code
    ).first()

    if not department:
        return None

    return {
        "id": department.id,
        "name": department.name,
        "code": department.code,
        "description": department.description
    }


def get_all_courses(db):
    courses = db.query(models.Course).all()

    return [
        {
            "id": course.id,
            "name": course.name,
            "code": course.code,
            "duration" :course.duration_years,
            "department_id": course.department_id
        }
        for course in courses
    ]


def get_course_by_code(db, course_code: str):

    course = db.query(models.Course).filter(
        models.Course.code == course_code
    ).first()

    if not course:
        return None

    return {
        "id": course.id,
        "name": course.name,
        "code": course.code,
        "duration": course.duration_years,
        "department_id": course.department_id
    }



def get_staff_by_id(db, staff_id: int):
    staff = db.query(models.Staff).filter(
        models.Staff.id == staff_id
    ).first()

    if not staff:
        return {"error": "Staff member not found"}

    return {
        "id": staff.id,
        "employee_number": staff.employee_number,
        "first_name": staff.first_name,
        "last_name": staff.last_name,
        "email": staff.email,
        "phone": staff.phone,
        "designation": staff.designation,
        "department_id": staff.department_id
    }