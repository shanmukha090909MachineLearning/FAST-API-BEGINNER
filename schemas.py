from pydantic import BaseModel, ConfigDict
from typing import Optional
from datetime import date


# =========================
# USER SCHEMAS
# =========================

class UserCreate(BaseModel):
    username: str
    email: str
    password: str
    role: str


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
  


# =========================
# DEPARTMENT SCHEMAS
# =========================

class DepartmentCreate(BaseModel):
    name: str
    code: str
    description: Optional[str] = None


class DepartmentUpdate(BaseModel):
    name: Optional[str] = None
    code: Optional[str] = None
    description: Optional[str] = None


class DepartmentResponse(BaseModel):
    id: int
    name: str
    code: str
    description: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)


# =========================
# COURSE SCHEMAS
# =========================

class CourseCreate(BaseModel):
    name: str
    code: str
    duration_years: int
    department_id: int


class CourseUpdate(BaseModel):
    name: Optional[str] = None
    code: Optional[str] = None
    duration_years: Optional[int] = None
    department_id: Optional[int] = None


class CourseResponse(BaseModel):
    id: int
    name: str
    code: str
    duration_years: int
    department_id: int

    model_config = ConfigDict(from_attributes=True)


# =========================
# STUDENT SCHEMAS
# =========================

class StudentCreate(BaseModel):
    admission_number: str
    first_name: str
    last_name: str
    email: str
    phone: Optional[str] = None
    gender: Optional[str] = None
    date_of_birth: Optional[date] = None
    admission_year: Optional[int] = None
    address: Optional[str] = None
    status: Optional[str] = "Active"
    course_id: int


class StudentUpdate(BaseModel):
    admission_number: Optional[str] = None
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    gender: Optional[str] = None
    date_of_birth: Optional[date] = None
    admission_year: Optional[int] = None
    address: Optional[str] = None
    status: Optional[str] = None
    course_id: Optional[int] = None




class StudentPatch(BaseModel):
    admission_number: Optional[str] = None
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    gender: Optional[str] = None
    date_of_birth: Optional[date] = None
    admission_year: Optional[int] = None
    address: Optional[str] = None
    status: Optional[str] = None
    course_id: Optional[int] = None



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


# =========================
# STAFF SCHEMAS
# =========================

class StaffCreate(BaseModel):
    employee_number: str
    first_name: str
    last_name: str
    email: str
    phone: Optional[str] = None
    designation: Optional[str] = None
    department_id: int


class StaffUpdate(BaseModel):
    employee_number: Optional[str] = None
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    designation: Optional[str] = None
    department_id: Optional[int] = None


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



class Token(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str
    user_id: int
    username: str
    role: str


class AdminUserCreate(BaseModel):
    username: str
    password: str
    role: str
    staff: Optional[StaffCreate] = None
    student: Optional[StudentCreate] = None    


class RefreshTokenRequest(BaseModel):
    refersh_token: str