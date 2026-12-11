from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import text
from database import async_engine
from schemas import *
from fastapi import HTTPException
from typing import Optional
from pydantic import BaseModel
from werkzeug.security import check_password_hash, generate_password_hash
from jose import  jwt
from datetime import datetime, timedelta, timezone
# from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pwdlib import PasswordHash
from fastapi.security import OAuth2PasswordRequestForm
from auth_dependencies import oauth2_scheme
from sqlalchemy.ext.asyncio import AsyncSession
from database import get_async_db
from sqlalchemy import select
from fastapi import Depends
from cloudinary_routes import router as cloudinary_router
from werkzeug.security import(
    generate_password_hash,
    check_password_hash
)

from auth_dependencies import (
    verify_access_token,
    verify_refresh_token,
    get_current_user,
    role_required,
    roles_required
)




from pwdlib import PasswordHash

import models
import crud
import ai_tools
import ai_agent
import os
from dotenv import load_dotenv







from database import engine, get_db
from schemas import (
    StudentCreate,
    StudentUpdate,
    StudentPatch,
    StudentResponse,
    DepartmentCreate,
    DepartmentUpdate,
    DepartmentResponse,
    CourseCreate,
    CourseUpdate,
    CourseResponse,
    StaffCreate,
    StaffUpdate,
    StaffResponse,
    UserLogin,
    UserResponse,
    StudentCreate,
    UserCreate,
    Token,
    AdminUserCreate
)

password_hash = PasswordHash.recommended()


load_dotenv()

# JWT Configuration
SECRET_KEY = os.getenv("SECRET_KEY")
ALGORITHM = os.getenv("ALGORITHM", "HS256")

ACCESS_TOKEN_EXPIRE_MINUTES = int(
    os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "30")
)

REFRESH_TOKEN_EXPIRE_DAYS = int(os.getenv("REFRESH_TOKEN_EXPIRE_DAYS","7"))

if not SECRET_KEY:
    raise ValueError("SECRET_KEY is missing from environment variables")


# Generate JWT Access Token
def create_access_token(data: dict):
    to_encode = data.copy()

    expire = datetime.now(timezone.utc) + timedelta(
        minutes=ACCESS_TOKEN_EXPIRE_MINUTES
    )

    to_encode.update({"exp": expire,"type" :"access"})

    encoded_jwt = jwt.encode(
        to_encode,
        SECRET_KEY,
        algorithm=ALGORITHM
    )

    return encoded_jwt




def create_refresh_token(data: dict):

    to_encode = data.copy()

    expire = datetime.now(timezone.utc) + timedelta(
        days=REFRESH_TOKEN_EXPIRE_DAYS
    )

    to_encode.update({
        "exp": expire,
        "type": "refresh"
    })

    encoded_jwt = jwt.encode(
        to_encode,
        SECRET_KEY,
        algorithm=ALGORITHM
    )

    return encoded_jwt


# Request schema
class AIChatRequest(BaseModel):
    message: str






# Verify JWT Access Token

# OAuth2 Bearer Token



# Create FastAPI application
app = FastAPI(
    title="Student Management System",
    openapi_tags=[
        {
            "name": "Admin",
        },

        {
            "name": "Staff",
        },

        {
            "name": "Students",
        },

        {
            "name": "Departments"
        },

        {
            "name": "Courses"
        }
    ]
)





@app.post("/auth/token", tags = ["Authentication"])
def login_for_swagger(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db)
):
    login_result = user_login(
        UserLogin(
            username=form_data.username,
            password=form_data.password
        ),
        db
    )

    return {
        "access_token": login_result["access_token"],
        "token_type": "bearer"
    }



#Register cloudinary
app.include_router(cloudinary_router)


# HOME
@app.get("/")
def home():
    return {"message": "Welcome to Student Management API"}


# ADMIN LOGIN

@app.post("/auth/admin-login", response_model=UserResponse, tags=["Admin"])
def admin_login(
    login: UserLogin,
    db: Session = Depends(get_db)
):
    admin = db.query(models.User).filter_by(
        username=login.username,
        role="admin",
        is_active=True
    ).first()

    if admin is None:
        raise HTTPException(
            status_code=401,
            detail="Invalid username or password"
        )

    # Verify password using the stored hash algorithm
    if admin.password_hash.startswith("$argon2"):
        password_valid = password_hash.verify(
            login.password,
            admin.password_hash
        )
    else:
        password_valid = check_password_hash(
            admin.password_hash,
            login.password
        )

        # Upgrade a valid Werkzeug hash to Argon2
        if password_valid:
            admin.password_hash = password_hash.hash(login.password)
            db.commit()

    if not password_valid:
        raise HTTPException(
            status_code=401,
            detail="Invalid username or password"
        )

    return admin

#auth login


@app.post("/auth/login", response_model=Token, tags=["Authentication"])
def user_login(
    login: UserLogin,
    db: Session = Depends(get_db)
):
    print(">>> USER_LOGIN FUNCTION CALLED <<<")

    # Retrieve active user
    user = db.query(models.User).filter(
        models.User.username == login.username,
        models.User.is_active == True
    ).first()

    print("USERNAME RECEIVED:", login.username)
    print("USER FOUND:", user is not None)

    if user is None:
        raise HTTPException(
            status_code=401,
            detail="Invalid username or password"
        )

    # Validate user role
    if user.role not in ["admin", "staff", "student"]:
        raise HTTPException(
            status_code=403,
            detail="Invalid user role"
        )

    # Password verification
    password_valid = False

    if user.password_hash.startswith("$argon2"):

        print("ARGON2 BRANCH ENTERED")

        password_valid = password_hash.verify(
            login.password,
            user.password_hash
        )

    else:

        print("WERKZEUG BRANCH ENTERED")

        password_valid = check_password_hash(
            user.password_hash,
            login.password
        )

        # Upgrade Werkzeug hash to Argon2
        if password_valid:
            user.password_hash = password_hash.hash(
                login.password
            )
            db.commit()

    print("PASSWORD VALID:", password_valid)

    if not password_valid:
        raise HTTPException(
            status_code=401,
            detail="Invalid username or password"
        )

    # Generate access token
    access_token = create_access_token(
        data={
            "sub": str(user.id),
            "role": user.role
        }
    )

    # Generate refresh token
    refresh_token = create_refresh_token(
        data={
            "sub": str(user.id),
            "role": user.role
        }
    )

    # Return response
    return {
        "access_token": access_token,
        "refresh_token": refresh_token,
        "token_type": "bearer",
        "user_id": user.id,
        "username": user.username,
        "role": user.role
    }




    

@app.post("/auth/refresh", tags=["Authentication"])
def refresh_access_token(
    request: RefreshTokenRequest,
    db: Session = Depends(get_db)
):
    # Step 1: Verify the refresh token
    payload = verify_refresh_token(request.refresh_token)

    # Step 2: Extract and validate the user ID
    try:
        user_id = int(payload["sub"])
    except (KeyError, TypeError, ValueError):
        raise HTTPException(
            status_code=401,
            detail="Invalid refresh token"
        )

    # Step 3: Find the active user in the database
    user = db.query(models.User).filter(
        models.User.id == user_id,
        models.User.is_active == True
    ).first()

    if user is None:
        raise HTTPException(
            status_code=401,
            detail="User not found or inactive"
        )

    # Step 4: Confirm the user's role is still valid
    if user.role not in ["admin", "staff", "student"]:
        raise HTTPException(
            status_code=403,
            detail="Invalid user role"
        )

    # Reject tokens issued under an outdated role
    if payload.get("role") != user.role:
        raise HTTPException(
            status_code=401,
            detail="User role has changed. Please log in again."
        )

    # Step 5: Generate a new access token
    new_access_token = create_access_token(
        data={
            "sub": str(user.id),
            "role": user.role
        }
    )

    # Step 6: Return the new access token
    return {
        "access_token": new_access_token,
        "token_type": "bearer"
    }









    # Verify password using the appropriate hashing algorithm
    # if user.password_hash.startswith("$argon2"):
    #     password_valid = password_hash.verify(
    #         login.password,
    #         user.password_hash
    #     )
    # else:
    #     password_valid = check_password_hash(
    #         user.password_hash,
    #         login.password
    #     )





        # # Upgrade old Werkzeug hash to Argon2
        # if password_valid:
        #     user.password_hash = password_hash.hash(login.password)
        #     db.commit()


        # print("PASSWORD VALID:", password_valid) 




    if user.password_hash.startswith("$argon2"):
        print("ARGON2 BRANCH ENTERED")


        password_valid = password_hash.verify(
            login.password, 
            user.password_hash
            )
        print("PASSWORD VALID:", password_valid)


    if not password_valid:
        raise HTTPException(
            status_code=401,
            detail="Invalid username or password"
        )

    if user.role not in ["admin", "staff", "student"]:
        raise HTTPException(
            status_code=403,
            detail="Invalid user role"
        )

    access_token = create_access_token(
        data={
            "sub": str(user.id),
            "role": user.role
        }
    )

    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user_id": user.id,
        "username": user.username,
        "role": user.role
    }



@app.post("/auth/register", response_model=UserResponse, tags=["Authentication"])
def register_user(
    user: UserCreate,
    db: Session = Depends(get_db)
):
    if user.role not in ["staff", "student"]:
        raise HTTPException(
            status_code=400,
            detail="Only Staff and Student registration is allowed"
        )

    existing_user = db.query(models.User).filter(
        models.User.username == user.username  
    ).first()

    if existing_user:
        raise HTTPException(
            status_code=400,
            detail="Username or email already exists"
        )

    new_user = models.User(
        username=user.username,
        email=user.email,
        password_hash=generate_password_hash(user.password),
        role=user.role,
        is_active=True
    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return new_user











@app.post("/admin/create-user", tags =["Admin"])
def admin_create_user(
    data: AdminUserCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(role_required("admin"))
):

    # Validate role and profile details
    if data.role == "staff":
        if data.staff is None or data.student is not None:
            raise HTTPException(
                status_code=400,
                detail="Staff details are required"
            )
        email = data.staff.email

    elif data.role == "student":
        if data.student is None or data.staff is not None:
            raise HTTPException(
                status_code=400,
                detail="Student details are required"
            )
        email = data.student.email

    else:
        raise HTTPException(
            status_code=400,
            detail="Only Staff and Student accounts can be created"
        )

    # Check duplicate login details
    existing_user = db.query(models.User).filter(
        (models.User.username == data.username) |
        (models.User.email == email)
    ).first()

    if existing_user:
        raise HTTPException(
            status_code=400,
            detail="Username or email already exists"
        )

    try:
        # Create login account
        new_user = models.User(
            username=data.username,
            email=email,
            password_hash=generate_password_hash(data.password),
            role=data.role,
            is_active=True
        )

        db.add(new_user)
        db.flush()

        # Create and link Staff profile
        if data.role == "staff":
            profile = models.Staff(
                **data.staff.model_dump(),
                user_id=new_user.id
            )

        # Create and link Student profile
        else:
            profile = models.Student(
                **data.student.model_dump(),
                user_id=new_user.id
            )

        db.add(profile)
        db.commit()
        db.refresh(new_user)

        return {
            "message": "User and profile created successfully",
            "user_id": new_user.id,
            "username": new_user.username,
            "role": new_user.role
        }

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=400,
            detail="Account creation failed. Check profile details and duplicate records."
        )

    



#Get studuent

@app.get("/students/", tags = ['Students'])
def read_students(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(
        roles_required(["staff", "admin"])
    )
):
    students = crud.get_students(db)
    return students









# Get STUDENT(me) or view student

@app.get("/students/me", response_model=StudentResponse, tags=["Students"])
def read_my_student_profile(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(role_required("student"))
):
    student = db.query(models.Student).filter(
        models.Student.user_id == current_user.id
    ).first()

    if student is None:
        raise HTTPException(
            status_code=404,
            detail="Student profile not found"
        )

    return student

#post student


# CREATE STUDENT
@app.post(
    "/students/",
    response_model=StudentResponse,
    status_code=201,
    tags=["Students"]
)
def create_student(
    student: StudentCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(role_required("admin"))
):
    return crud.create_student(db, student)







#Get Student(student_id) or view student

@app.get("/students/{student_id}", response_model=StudentResponse, tags = ["Students"])
def read_student_by_id(
    student_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(
        roles_required(["admin", "staff", "student"])
    )
):
    student = crud.get_student(db, student_id)

    if student is None:
        raise HTTPException(
            status_code=404,
            detail="Student not found"
        )

    # Students can access only their own profile
    if current_user.role == "student":
        if student.user_id != current_user.id:
            raise HTTPException(
                status_code=403,
                detail="You can only access your own profile"
            )

    return student









# UPDATE STUDENT
# UPDATE STUDENT
@app.put("/students/{student_id}", response_model=StudentResponse, tags=["Students"])
def update_student(
    student_id: int,
    student: StudentUpdate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(
        roles_required(["admin"])
    )
):

    updated_student = crud.update_student(
        db, student_id, student
    )

    if updated_student is None:
        raise HTTPException(
            status_code=404,
            detail="Student not found"
        )

    return updated_student




#Patch Student
@app.patch("/students/{student_id}", response_model=StudentResponse, tags=["Students"])
def patch_student(
    student_id: int,
    student: StudentPatch,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(role_required("admin"))
):

    updated_student = crud.patch_student(
        db, student_id, student
    )

    if updated_student is None:
        raise HTTPException(
            status_code=404,
            detail="Student not found"
        )

    return updated_student






# DELETE STUDENT
@app.delete("/students/{student_id}",tags = ["Students"])
def delete_student(
    student_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(
        roles_required(["admin"])
    )
):

    deleted_student = crud.delete_student(db, student_id)

    if deleted_student is None:
        raise HTTPException(
            status_code=404,
            detail="Student not found"
        )

    return {
        "message": "Student deleted successfully",
        "student_id": student_id
    }








@app.get("/ai/test-my-profile", tags=["AI Agent"])
def ai_test_my_profile(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(role_required("student"))
):
    student_profile = ai_tools.get_my_student_profile(
        db,
        current_user.id
    )

    if student_profile is None:
        raise HTTPException(
            status_code=404,
            detail="Student profile not found"
        )

    return student_profile



# ==============================
# DEPARTMENT API ENDPOINTS
# ==============================

# CREATE DEPARTMENT
@app.post("/departments/", response_model=DepartmentResponse, status_code=201, tags = ["Departments"])
def create_department(
    department: DepartmentCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(role_required("admin"))
):
    return crud.create_department(db, department)





# GET ALL DEPARTMENTS
@app.get("/departments/", response_model=list[DepartmentResponse], tags = ["Departments"])
def read_departments(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(role_required("admin"))
):
    return crud.get_departments(db)


# GET DEPARTMENT BY ID
# GET DEPARTMENT BY ID
@app.get("/departments/{department_id}", response_model=DepartmentResponse, tags = ["Departments"])
def read_department(
    department_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(role_required("admin"))
):
    department = crud.get_department(db, department_id)

    if department is None:
        raise HTTPException(
            status_code=404,
            detail="Department not found"
        )

    return department



# UPDATE DEPARTMENT
@app.put("/departments/{department_id}", response_model=DepartmentResponse, tags = ["Departments"])
def update_department(
    department_id: int,
    department: DepartmentUpdate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(role_required("admin"))
):
    updated_department = crud.update_department(
        db, department_id, department
    )

    if updated_department is None:
        raise HTTPException(
            status_code=404,
            detail="Department not found"
        )

    return updated_department








#Patch DEPARTMENT

@app.patch(
    "/departments/{department_id}",
    response_model=DepartmentResponse,
    tags=["Departments"]
)
def patch_department(
    department_id: int,
    department_data: DepartmentUpdate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(role_required("admin"))
):
    department = crud.get_department(db, department_id)

    if department is None:
        raise HTTPException(
            status_code=404,
            detail="Department not found"
        )

    updated_department = crud.update_department(
        db,
        department_id,
        department_data
    )

    return updated_department





# DELETE DEPARTMENT
@app.delete("/departments/{department_id}", tags = ["Departments"])
def delete_department(
    department_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(role_required("admin"))
):
    deleted_department = crud.delete_department(db, department_id)

    if deleted_department is None:
        raise HTTPException(
            status_code=404,
            detail="Department not found"
        )

    return {
        "message": "Department deleted successfully",
        "department_id": department_id
    }

# ==============================
# COURSE API ENDPOINTS
# ==============================

# CREATE COURSE
@app.post("/courses/", response_model=CourseResponse, status_code=201, tags = ["Courses"])
def create_course(
    course: CourseCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(role_required("admin"))
):
    return crud.create_course(db, course)


# GET ALL COURSES
@app.get("/courses/", response_model=list[CourseResponse], tags = ["Courses"])
def read_courses(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(role_required("admin"))
):
    return crud.get_courses(db)


# GET COURSE BY ID
@app.get("/courses/{course_id}", response_model=CourseResponse, tags = ["Courses"])
def read_course(
    course_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(role_required("admin"))
):
    course = crud.get_course(db, course_id)

    if course is None:
        raise HTTPException(status_code=404, detail="Course not found")

    return course

# UPDATE COURSE
@app.put("/courses/{course_id}", response_model=CourseResponse, tags = ["Courses"])
def update_course(
    course_id: int,
    course: CourseUpdate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(role_required("admin"))
):
    updated_course = crud.update_course(db, course_id, course)

    if updated_course is None:
        raise HTTPException(status_code=404, detail="Course not found")

    return updated_course



#Patch COURSE

@app.patch(
    "/courses/{course_id}",
    response_model=CourseResponse,
    tags=["Courses"]
)
def patch_course(
    course_id: int,
    course_data: CourseUpdate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(role_required("admin"))
):
    course = crud.get_course(db, course_id)

    if course is None:
        raise HTTPException(
            status_code=404,
            detail="Course not found"
        )

    updated_course = crud.update_course(
        db,
        course_id,
        course_data
    )

    return updated_course



# DELETE COURSE

@app.delete("/courses/{course_id}", tags = ["Courses"])
def delete_course(
    course_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(role_required("admin"))
):
    deleted_course = crud.delete_course(db, course_id)

    if deleted_course is None:
        raise HTTPException(status_code=404, detail="Course not found")

    return {
        "message": "Course deleted successfully",
        "course_id": course_id
    }

# ==============================
# STAFF API ENDPOINTS
# ==============================

# CREATE STAFF
@app.post("/staff/", response_model=StaffResponse, status_code=201, tags = ["Staff"])
def create_staff(
    staff: StaffCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(role_required("admin"))
):
    return crud.create_staff(db, staff)



# GET ALL STAFF
# GET ALL STAFF
@app.get("/staff/", response_model=list[StaffResponse], tags = ["Staff"])
def read_staff_members(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(role_required("admin"))
):
    return crud.get_staff_members(db)

# GET STAFF BY ID
# GET STAFF BY ID / GET MY STAFF PROFILE
# GET MY STAFF PROFILE
@app.get("/staff/me", response_model=StaffResponse, tags=["Staff"])
def read_my_staff_profile(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(role_required("staff"))
):
    staff_member = db.query(models.Staff).filter(
        models.Staff.user_id == current_user.id
    ).first()

    if staff_member is None:
        raise HTTPException(
            status_code=404,
            detail="Staff profile not found"
        )

    return staff_member


# GET STAFF BY ID
@app.get("/staff/{staff_id}", response_model=StaffResponse, tags=["Staff"])
def read_staff_by_id(
    staff_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(role_required("admin"))
):
    staff_member = crud.get_staff(db, staff_id)

    if staff_member is None:
        raise HTTPException(
            status_code=404,
            detail="Staff member not found"
        )

    return staff_member







# UPDATE STAFF

@app.put("/staff/{staff_id}", response_model=StaffResponse, tags = ["Staff"])
def update_staff(
    staff_id: int,
    staff: StaffUpdate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(role_required("admin"))
):
    updated_staff = crud.update_staff(db, staff_id, staff)

    if updated_staff is None:
        raise HTTPException(status_code=404, detail="Staff member not found")

    return updated_staff


#PATCH STAFF

@app.patch(
    "/staff/{staff_id}",
    response_model=StaffResponse,
    tags=["Staff"]
)
def patch_staff(
    staff_id: int,
    staff_data: StaffUpdate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(role_required("admin"))
):
    staff_member = crud.get_staff(db, staff_id)

    if staff_member is None:
        raise HTTPException(
            status_code=404,
            detail="Staff member not found"
        )

    updated_staff = crud.update_staff(
        db,
        staff_id,
        staff_data
    )

    return updated_staff






# DELETE STAFF
@app.delete("/staff/{staff_id}", tags = ["Staff"])
def delete_staff(
    staff_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(role_required("admin"))
):
    deleted_staff = crud.delete_staff(db, staff_id)

    if deleted_staff is None:
        raise HTTPException(status_code=404, detail="Staff member not found")

    return {
        "message": "Staff member deleted successfully",
        "staff_id": staff_id
    }



@app.get("/test-async-db")
async def test_async_db():
    async with async_engine.connect() as connection:
        result = await connection.execute(text("SELECT 1"))

        return {
            "message": "Async database connection successful",
            "result": result.scalar()
        }




# Existing synchronous Student API


# New asynchronous Student API
@app.get("/async-students/")
async def get_students_async(
    db: AsyncSession = Depends(get_async_db)
):
    result = await db.execute(
        select(models.Student)
    )

    students = result.scalars().all()

    return students









@app.get("/ai/test-tool-execution", tags=["AI Agent"])
def test_ai_tool_execution(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(role_required("student"))
):
    messages = [
        {
            "role": "system",
            "content": (
                "You are a Student Management AI Assistant. "
                "When asked for the student's own profile, "
                "use get_my_student_profile. "
                "Explain the retrieved information clearly. "
                "Never invent student information."
            )
        },
        {
            "role": "user",
            "content": "Show me my student profile."
        }
    ]

    # Step 1: Ask Qwen3
    response = ai_agent.ask_qwen3(messages)

    # Step 2: Execute the requested tool and send its result
    # back to Qwen3 for a natural-language answer.
    answer = ai_agent.complete_tool_call(
        messages,
        response,
        db,
        current_user
    )

    return {
        "answer": answer
    }






@app.post("/ai/chat", tags=["AI Agent"])
def ai_chat(
    request: AIChatRequest,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(
        roles_required(["admin", "staff", "student"])
    )
):



    message = request.message.lower()

    if current_user.role == "student" and any(
        word in message
        for word in ["profile", "course", "admission", "my details"]
    ):
        profile = ai_tools.get_my_profile(
            db,
            current_user.id,
            current_user.role
        )

        if profile is None:
            raise HTTPException(
                status_code=404,
                detail="Student profile not found"
            )

        if "course" in message:
            course_name = profile.get("course_name")
            course_id = profile.get("course_id")

            if course_name is None:
                answer = (
                    f"Your course ID is {course_id}, "
                    "but no linked course name was found in the database."
                )
            else:
                answer = (
                    f"Your course is {course_name} "
                    f"(Course ID: {course_id})."
                )

            return {"answer": answer}






    messages = [
        {
            "role": "system",
            "content": (
                            "You are a Student Management AI Assistant. "
                            "Answer clearly and accurately. "
                            "Use get_my_profile when a user asks about their own profile "
                            "or personal course details. "
                            "Use get_all_students when an admin requests all student records. "
                            "Never invent database information. "
                            "Never claim to have retrieved records unless a tool returns them."
                        )
        },
        {
            "role": "user",
            "content": request.message
        }
    ]

    response = ai_agent.ask_qwen3(messages)

    answer = ai_agent.complete_tool_call(
        messages,
        response,
        db,
        current_user
    )

    return {"answer": answer}




