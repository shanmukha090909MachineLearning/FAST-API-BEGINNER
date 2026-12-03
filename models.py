
from sqlalchemy import (
    Column,
    Integer,
    String,
    Boolean,
    Text,
    Date,
    DateTime,
    ForeignKey
)
from sqlalchemy.orm import relationship
from datetime import datetime

from database import Base


# =====================================
# 1. USER TABLE
# =====================================

class User(Base):

    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(100), unique=True, nullable=False)
    email = Column(String(120), unique=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    role = Column(String(20), nullable=False)
    is_active = Column(Boolean, default=True)


# =====================================
# 2. DEPARTMENT TABLE
# =====================================

class Department(Base):

    __tablename__ = "departments"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), unique=True, nullable=False)
    code = Column(String(20), unique=True, nullable=False)
    description = Column(Text)

    courses = relationship(
        "Course",
        back_populates="department"
    )

    staff_members = relationship(
        "Staff",
        back_populates="department"
    )


# =====================================
# 3. COURSE TABLE
# =====================================

class Course(Base):

    __tablename__ = "courses"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    code = Column(String(20), unique=True, nullable=False)
    duration_years = Column(Integer, nullable=False)

    department_id = Column(
        Integer,
        ForeignKey("departments.id"),
        nullable=False
    )

    department = relationship(
        "Department",
        back_populates="courses"
    )

    students = relationship(
        "Student",
        back_populates="course"
    )


# =====================================
# 4. STUDENT TABLE
# =====================================

class Student(Base):

    __tablename__ = "students"

    id = Column(Integer, primary_key=True, index=True)

    user_id = Column(
        Integer,
        ForeignKey("users.id"),
        unique=True,
        nullable=True
    )

    admission_number = Column(
        String(30),
        unique=True,
        nullable=False
    )

    first_name = Column(String(100), nullable=False)
    last_name = Column(String(100), nullable=False)

    email = Column(String(120), unique=True, nullable=False)
    phone = Column(String(15))

    gender = Column(String(20))
    date_of_birth = Column(Date)

    admission_year = Column(Integer)
    address = Column(Text)

    # Cloudinary profile picture URL
    profile_picture_url = Column(
        Text,
        nullable=True
    )

    status = Column(
        String(20),
        default="Active"
    )

    course_id = Column(
        Integer,
        ForeignKey("courses.id"),
        nullable=False
    )

    course = relationship(
        "Course",
        back_populates="students"
    )

    # Student can have multiple documents
    documents = relationship(
        "StudentDocument",
        back_populates="student",
        cascade="all, delete-orphan"
    )


# =====================================
# 5. STAFF TABLE
# =====================================

class Staff(Base):

    __tablename__ = "staff"

    id = Column(Integer, primary_key=True, index=True)

    user_id = Column(
        Integer,
        ForeignKey("users.id"),
        unique=True,
        nullable=True
    )

    employee_number = Column(
        String(30),
        unique=True,
        nullable=False
    )

    first_name = Column(String(100), nullable=False)
    last_name = Column(String(100), nullable=False)

    email = Column(String(120), unique=True, nullable=False)
    phone = Column(String(15))

    designation = Column(String(100))

    department_id = Column(
        Integer,
        ForeignKey("departments.id"),
        nullable=False
    )

    department = relationship(
        "Department",
        back_populates="staff_members"
    )


# =====================================
# 6. STUDENT DOCUMENT TABLE
# =====================================

class StudentDocument(Base):

    __tablename__ = "student_documents"

    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    student_id = Column(
        Integer,
        ForeignKey("students.id"),
        nullable=False
    )

    document_name = Column(
        String(255),
        nullable=False
    )

    file_type = Column(
        String(50),
        nullable=False
    )

    file_url = Column(
        Text,
        nullable=False
    )

    public_id = Column(
        String(255),
        nullable=False
    )

    uploaded_at = Column(
        DateTime,
        default=datetime.utcnow,
        nullable=False
    )

    # Each document belongs to one student
    student = relationship(
        "Student",
        back_populates="documents"
    )
