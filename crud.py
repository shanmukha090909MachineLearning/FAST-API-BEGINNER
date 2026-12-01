
from sqlalchemy.orm import Session

from models import Student, Department, Course, Staff



from schemas import (
    StudentCreate,
    StudentUpdate,
    StudentPatch,
    DepartmentCreate,
    DepartmentUpdate,
    CourseCreate,
    CourseUpdate,
    StaffCreate,
    StaffUpdate
)


# CREATE
def create_student(db: Session, student: StudentCreate):

    db_student = Student(**student.model_dump())

    db.add(db_student)
    db.commit()
    db.refresh(db_student)

    return db_student


# READ ALL
def get_students(db: Session):

    return db.query(Student).all()


# READ ONE
def get_student(db: Session, student_id: int):

    return db.query(Student).filter(
        Student.id == student_id
    ).first()


# UPDATE
def update_student(
    db: Session,
    student_id: int,
    student: StudentUpdate
):

    db_student = get_student(db, student_id)

    if db_student is None:
        return None

    update_data = student.model_dump(exclude_unset=True)

    for key, value in update_data.items():
        setattr(db_student, key, value)

    db.commit()
    db.refresh(db_student)

    return db_student


# DELETE
def delete_student(db: Session, student_id: int):

    db_student = get_student(db, student_id)

    if db_student is None:
        return None

    db.delete(db_student)
    db.commit()

    return db_student

def patch_student(db: Session, student_id: int, student: StudentPatch):

    db_student = db.query(Student).filter(
        Student.id == student_id
    ).first()

    if db_student is None:
        return None

    update_data = student.model_dump(exclude_unset=True)

    for key, value in update_data.items():
        setattr(db_student, key, value)

    db.commit()
    db.refresh(db_student)

    return db_student


# ==============================
# DEPARTMENT CRUD OPERATIONS
# ==============================

# CREATE DEPARTMENT
def create_department(db: Session, department: DepartmentCreate):
    db_department = Department(**department.model_dump())

    db.add(db_department)
    db.commit()
    db.refresh(db_department)

    return db_department


# READ ALL DEPARTMENTS
def get_departments(db: Session):
    return db.query(Department).all()


# READ ONE DEPARTMENT
def get_department(db: Session, department_id: int):
    return db.query(Department).filter(
        Department.id == department_id
    ).first()


# UPDATE DEPARTMENT
def update_department(
    db: Session,
    department_id: int,
    department: DepartmentUpdate
):
    db_department = get_department(db, department_id)

    if db_department is None:
        return None

    update_data = department.model_dump(exclude_unset=True)

    for key, value in update_data.items():
        setattr(db_department, key, value)

    db.commit()
    db.refresh(db_department)

    return db_department


# DELETE DEPARTMENT
def delete_department(db: Session, department_id: int):
    db_department = get_department(db, department_id)

    if db_department is None:
        return None

    db.delete(db_department)
    db.commit()

    return db_department

# ==============================
# COURSE CRUD OPERATIONS
# ==============================

# CREATE COURSE
def create_course(db: Session, course: CourseCreate):
    db_course = Course(**course.model_dump())

    db.add(db_course)
    db.commit()
    db.refresh(db_course)

    return db_course


# READ ALL COURSES
def get_courses(db: Session):
    return db.query(Course).all()


# READ ONE COURSE
def get_course(db: Session, course_id: int):
    return db.query(Course).filter(Course.id == course_id).first()


# UPDATE COURSE
def update_course(db: Session, course_id: int, course: CourseUpdate):
    db_course = get_course(db, course_id)

    if db_course is None:
        return None

    update_data = course.model_dump(exclude_unset=True)

    for key, value in update_data.items():
        setattr(db_course, key, value)

    db.commit()
    db.refresh(db_course)

    return db_course


# DELETE COURSE
def delete_course(db: Session, course_id: int):
    db_course = get_course(db, course_id)

    if db_course is None:
        return None

    db.delete(db_course)
    db.commit()

    return db_course


# ==============================
# STAFF CRUD OPERATIONS
# ==============================

# CREATE STAFF
def create_staff(db: Session, staff: StaffCreate):
    db_staff = Staff(**staff.model_dump())

    db.add(db_staff)
    db.commit()
    db.refresh(db_staff)

    return db_staff


# READ ALL STAFF
def get_staff_members(db: Session):
    return db.query(Staff).all()


# READ ONE STAFF MEMBER
def get_staff(db: Session, staff_id: int):
    return db.query(Staff).filter(Staff.id == staff_id).first()


# UPDATE STAFF
def update_staff(db: Session, staff_id: int, staff: StaffUpdate):
    db_staff = get_staff(db, staff_id)

    if db_staff is None:
        return None

    update_data = staff.model_dump(exclude_unset=True)

    for key, value in update_data.items():
        setattr(db_staff, key, value)

    db.commit()
    db.refresh(db_staff)

    return db_staff


# DELETE STAFF
def delete_staff(db: Session, staff_id: int):
    db_staff = get_staff(db, staff_id)

    if db_staff is None:
        return None

    db.delete(db_staff)
    db.commit()

    return db_staff