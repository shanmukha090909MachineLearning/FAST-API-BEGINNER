
from datetime import date
import re
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field, field_validator


# --------------------------------------------------
# USER SCHEMAS
# --------------------------------------------------

class UserCreate(BaseModel):
    username: str = Field(min_length=3, max_length=100)
    email: str = Field(max_length=120)
    password: str = Field(min_length=8, max_length=128)
    role: str

    @field_validator("email")
    @classmethod
    def validate_email(cls, value):
        value = value.strip()
        pattern = r"^[^@\s]+@[^@\s]+\.[^@\s]+$"

        if not re.match(pattern, value):
            raise ValueError("Invalid email address")

        return value

    @field_validator("username")
    @classmethod
    def validate_username(cls, value):
        value = value.strip()

        if not value:
            raise ValueError("Username cannot be empty")

        return value


class UserResponse(BaseModel):
    id: int
    username: str
    email: str
    role: str
    is_active: bool

    model_config = ConfigDict(from_attributes=True)


class UserLogin(BaseModel):
    username: str
    password: str


# --------------------------------------------------
# DEPARTMENT SCHEMAS
# --------------------------------------------------

class DepartmentCreate(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    code: str = Field(min_length=1, max_length=20)
    description: Optional[str] = None


class DepartmentUpdate(BaseModel):
    name: Optional[str] = Field(default=None, min_length=1, max_length=100)
    code: Optional[str] = Field(default=None, min_length=1, max_length=20)
    description: Optional[str] = None


class DepartmentResponse(BaseModel):
    id: int
    name: str
    code: str
    description: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)


# --------------------------------------------------
# COURSE SCHEMAS
# --------------------------------------------------

class CourseCreate(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    code: str = Field(min_length=1, max_length=20)
    duration_years: int = Field(ge=1, le=10)
    department_id: int = Field(gt=0)


class CourseUpdate(BaseModel):
    name: Optional[str] = Field(default=None, min_length=1, max_length=100)
    code: Optional[str] = Field(default=None, min_length=1, max_length=20)
    duration_years: Optional[int] = Field(default=None, ge=1, le=10)
    department_id: Optional[int] = Field(default=None, gt=0)


class CourseResponse(BaseModel):
    id: int
    name: str
    code: str
    duration_years: int
    department_id: int

    model_config = ConfigDict(from_attributes=True)


# --------------------------------------------------
# STUDENT SCHEMAS
# --------------------------------------------------

class StudentCreate(BaseModel):
    admission_number: str = Field(min_length=1, max_length=30)
    first_name: str = Field(min_length=1, max_length=100)
    last_name: str = Field(min_length=1, max_length=100)
    email: str = Field(max_length=120)

    phone: Optional[str] = Field(default=None, max_length=15)
    gender: Optional[str] = Field(default=None, max_length=20)
    date_of_birth: Optional[date] = None
    admission_year: Optional[int] = Field(default=None, ge=1900, le=2100)
    address: Optional[str] = None
    status: Optional[str] = Field(default="Active", max_length=20)
    course_id: int = Field(gt=0)

    @field_validator("email")
    @classmethod
    def validate_email(cls, value):
        value = value.strip()
        pattern = r"^[^@\s]+@[^@\s]+\.[^@\s]+$"

        if not re.match(pattern, value):
            raise ValueError("Invalid student email address")

        return value

    @field_validator("date_of_birth")
    @classmethod
    def validate_date_of_birth(cls, value):
        if value is not None and value > date.today():
            raise ValueError("Date of birth cannot be in the future")

        return value


class StudentUpdate(BaseModel):
    admission_number: Optional[str] = Field(default=None, min_length=1, max_length=30)
    first_name: Optional[str] = Field(default=None, min_length=1, max_length=100)
    last_name: Optional[str] = Field(default=None, min_length=1, max_length=100)
    email: Optional[str] = Field(default=None, max_length=120)
    phone: Optional[str] = Field(default=None, max_length=15)
    gender: Optional[str] = Field(default=None, max_length=20)
    date_of_birth: Optional[date] = None
    admission_year: Optional[int] = Field(default=None, ge=1900, le=2100)
    address: Optional[str] = None
    status: Optional[str] = Field(default=None, max_length=20)
    course_id: Optional[int] = Field(default=None, gt=0)


class StudentPatch(BaseModel):
    admission_number: Optional[str] = Field(default=None, min_length=1, max_length=30)
    first_name: Optional[str] = Field(default=None, min_length=1, max_length=100)
    last_name: Optional[str] = Field(default=None, min_length=1, max_length=100)
    email: Optional[str] = Field(default=None, max_length=120)
    phone: Optional[str] = Field(default=None, max_length=15)
    gender: Optional[str] = Field(default=None, max_length=20)
    date_of_birth: Optional[date] = None
    admission_year: Optional[int] = Field(default=None, ge=1900, le=2100)
    address: Optional[str] = None
    status: Optional[str] = Field(default=None, max_length=20)
    course_id: Optional[int] = Field(default=None, gt=0)


class StudentResponse(BaseModel):
    id: int
    admission_number: str
    first_name: str
    last_name: str
    email: str
    phone: Optional[str] = None
    gender: Optional[str] = None
    date_of_birth: Optional[date] = None
    admission_year: Optional[int] = None
    address: Optional[str] = None
    status: Optional[str] = None
    profile_picture_url: Optional[str] = None
    course_id: int

    model_config = ConfigDict(from_attributes=True)


# --------------------------------------------------
# STAFF SCHEMAS
# --------------------------------------------------

class StaffCreate(BaseModel):
    employee_number: str = Field(min_length=1, max_length=30)
    first_name: str = Field(min_length=1, max_length=100)
    last_name: str = Field(min_length=1, max_length=100)
    email: str = Field(max_length=120)

    phone: Optional[str] = Field(default=None, max_length=15)
    designation: Optional[str] = Field(default=None, max_length=100)
    department_id: int = Field(gt=0)

    @field_validator("email")
    @classmethod
    def validate_email(cls, value):
        value = value.strip()
        pattern = r"^[^@\s]+@[^@\s]+\.[^@\s]+$"

        if not re.match(pattern, value):
            raise ValueError("Invalid staff email address")

        return value


class StaffUpdate(BaseModel):
    employee_number: Optional[str] = Field(default=None, min_length=1, max_length=30)
    first_name: Optional[str] = Field(default=None, min_length=1, max_length=100)
    last_name: Optional[str] = Field(default=None, min_length=1, max_length=100)
    email: Optional[str] = Field(default=None, max_length=120)
    phone: Optional[str] = Field(default=None, max_length=15)
    designation: Optional[str] = Field(default=None, max_length=100)
    department_id: Optional[int] = Field(default=None, gt=0)


class StaffResponse(BaseModel):
    id: int
    employee_number: str
    first_name: str
    last_name: str
    email: str
    phone: Optional[str] = None
    designation: Optional[str] = None
    department_id: int

    model_config = ConfigDict(from_attributes=True)


# --------------------------------------------------
# AUTHENTICATION SCHEMAS
# --------------------------------------------------

class Token(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str
    user_id: int
    username: str
    role: str


class AdminUserCreate(BaseModel):
    username: str = Field(min_length=3, max_length=100)
    password: str = Field(min_length=8, max_length=128)
    role: str

    staff: Optional[StaffCreate] = None
    student: Optional[StudentCreate] = None


class RefreshTokenRequest(BaseModel):
    refresh_token: str
