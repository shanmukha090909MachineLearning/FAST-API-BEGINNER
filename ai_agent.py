import ollama
import  ai_tools
import json

MODEL_NAME = "qwen3:1.7b"

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "get_my_profile",
            "description": (
                "Retrieve the authenticated user's "
                "own profile information."
            ),
            "parameters": {
                "type": "object",
                "properties": {},
                "required": []
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_all_students",
            "description": (
                "Retrieve all student records from the database. "
                "Use only when an authorized admin requests all students."
            ),
            "parameters": {
                "type": "object",
                "properties": {},
                "required": []
            }
        }
    },




    {
        "type": "function",
        "function": {
            "name": "get_student_by_id",
            "description": (
                "Retrieve exactly ONE student profile using the student's ID. "
                "Use this whenever an authorized admin asks about a specific "
                "student by ID, such as 'show student ID 6', "
                "'get details of student 6', or 'student_id = 6'. "
                "Do NOT use get_all_students for a specific student ID."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "student_id": {
                        "type": "integer",
                        "description": "The exact ID of the student to retrieve."
                    }
                },
                "required": ["student_id"]
            }
        }
    },


    {
    "type": "function",
    "function": {
        "name": "get_all_staff",
        "description": (
            "Retrieve all staff profiles. "
            "Use this when the user asks to show or list all staff members."
        ),
        "parameters": {
            "type": "object",
            "properties": {},
            "required": []
        }
    }
    },

    {
    "type": "function",
    "function": {
        "name": "get_staff_by_id",
        "description": "Retrieve one staff member using their database staff ID. Use this when an admin asks for a specific staff member by ID.",
        "parameters": {
            "type": "object",
            "properties": {
                "staff_id": {
                    "type": "integer",
                    "description": "The database ID of the staff member"
                }
            },
            "required": ["staff_id"]
        }
    }
},



    # Tool 6: Get staff by employee number
    {
        "type": "function",
        "function": {
            "name": "get_staff_by_employee_number",
            "description": (
                "Retrieve exactly one staff profile using employee_number. "
                "Use when the user asks for a specific staff member "
                "by employee number, such as EMP1005. "
                "Do not use get_all_staff for a specific employee."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "employee_number": {
                        "type": "string",
                        "description": "The exact employee number."
                    }
                },
                "required": ["employee_number"]
            }
        }
    },

    # Tool 7: Get department by code
    {
        "type": "function",
        "function": {
            "name": "get_department_by_code",
            "description": (
                "Retrieve exactly one department using its department code. "
                "Use when the user asks for a specific department by code."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "department_code": {
                        "type": "string",
                        "description": "The exact department code."
                    }
                },
                "required": ["department_code"]
            }
        }
    },

    # Tool 8: Get course by code
    {
        "type": "function",
        "function": {
            "name": "get_course_by_code",
            "description": (
                "Retrieve exactly one course using its course code. "
                "Use when the user asks for a specific course by code."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "course_code": {
                        "type": "string",
                        "description": "The exact course code."
                    }
                },
                "required": ["course_code"]
            }
        }
    },




   {
    "type": "function",
    "function": {
        "name": "get_all_departments",
        "description": (
            "Retrieve all department records from the Student Management System. "
            "Use this when the user asks to show or list all departments."
        ),
        "parameters": {
            "type": "object",
            "properties": {},
            "required": []
        }
    }
    },


    {
    "type": "function",
    "function": {
        "name": "get_all_courses",
        "description": (
            "Retrieve all course records from the Student Management System. "
            "Use this when the user asks to show or list all courses."
        ),
        "parameters": {
            "type": "object",
            "properties": {},
            "required": []
        }
    }
}

]




def ask_qwen3(messages):
    response = ollama.chat(
        model=MODEL_NAME,
        messages=messages,
        tools=TOOLS
    )

    return response.message



def execute_tool(tool_call, db, current_user):

    tool_name = tool_call.function.name

    # Tool 1: Retrieve authenticated user's own profile
    if tool_name == "get_my_profile":

        result = ai_tools.get_my_profile(
            db,
            current_user.id,
            current_user.role
        )

        if result is None:
            return {"error": "Profile not found"}

        return result

    # Tool 2: Retrieve all student records
    elif tool_name == "get_all_students":    

        # Only admin can access all student records
        if current_user.role != "admin":
            return {
                "error": "Access denied. Admin permission required."
            }

        result = ai_tools.get_all_students(db)

        return result



    #tool 3: Retrieve a specific student by ID

    # Retrieve one specific student by ID
    elif tool_name == "get_student_by_id":

        # Only Admin can retrieve a specific student using this tool
        if current_user.role != "admin":
            return {
                "error": "Access denied. Admin permission required."
            }

        arguments = tool_call.function.arguments

        # Ollama may provide arguments as a JSON string
        if isinstance(arguments, str):
            arguments = json.loads(arguments)

        student_id = arguments.get("student_id")

        result = ai_tools.get_student_by_id(
            db,
            student_id
        )

        if result is None:
            return {
                "error": f"No student found with ID {student_id}."
            }

        return result


    # Tool 4: Retrieve all staff profiles
    elif tool_name == "get_all_staff":

        if current_user.role != "admin":
            return {
                "error": "Access denied. Only admins can view all staff profiles."
            }

        result = ai_tools.get_all_staff(db)

        return result





    #TOOL: 5: Retrieve a specific staff member by employee number
    elif tool_name == "get_staff_by_employee_number":

        if current_user.role != "admin":
            return {
                "error": "Access denied. Only admins can view staff profiles."
            }

        arguments = tool_call.function.arguments

        # Ollama may provide arguments as a JSON string
        if isinstance(arguments, str):
            arguments = json.loads(arguments)

        employee_number = arguments.get("employee_number")

        result = ai_tools.get_staff_by_employee_number(
            db,
            employee_number
        )

        if result is None:
            return {
                "error": f"No staff member found with employee number {employee_number}."
            }

        return result
    




    #Tool: 6: Retrieve a specific staff member by staff ID
    elif tool_name == "get_staff_by_id":
        if current_user.role != "admin":
            return {
                "error": "Access denied. Only admins can view staff profiles."
            }

        arguments = tool_call.function.arguments

        # Ollama may provide arguments as a JSON string
        if isinstance(arguments, str):
            arguments = json.loads(arguments)

        staff_id = arguments.get("staff_id")

        result = ai_tools.get_staff_by_id(
            db,
            staff_id
        )

        if result is None:
            return {
                "error": f"No staff member found with ID {staff_id}."
            }

        return result



    #Tool 4: Retrieve all department records
    elif tool_name == "get_all_departments":
        if current_user.role != "admin":
            return {
                "error": "Access denied. Only admins can view all department records."
            }

        result = ai_tools.get_all_departments(db)

        return result



    #Tool 5: Retrieve a specific department by department code
    elif tool_name == "get_department_by_code":

        if current_user.role != "admin":
            return {
                "error": "Access denied. Only admins can view department records."
            }

        arguments = tool_call.function.arguments

        # Ollama may provide arguments as a JSON string
        if isinstance(arguments, str):
            arguments = json.loads(arguments)

        department_code = arguments.get("department_code")

        result = ai_tools.get_department_by_code(
            db,
            department_code
        )

        if result is None:
            return {
                "error": f"No department found with code {department_code}."
            }

        return result

    #Tool 5: Retrieve all course records
    elif tool_name == "get_all_courses":
        if current_user.role != "admin":
            return {
                "error": "Access denied. Only admins can view all course records."
            }

        result = ai_tools.get_all_courses(db)

        return result

    #Tool 6: Retrieve a specific course by course code
    elif tool_name == "get_course_by_code":

        if current_user.role != "admin":
            return {
                "error": "Access denied. Only admins can view course records."
            }

        arguments = tool_call.function.arguments

        # Ollama may provide arguments as a JSON string
        if isinstance(arguments, str):
            arguments = json.loads(arguments)

        course_code = arguments.get("course_code")

        result = ai_tools.get_course_by_code(
            db,
            course_code
        )

        if result is None:
            return {
                "error": f"No course found with code {course_code}."
            }

        return result



    else:
        return {"error": f"Unknown tool: {tool_name}"}


def complete_tool_call(messages, response, db, current_user):

    if not response.tool_calls:
        return response.content

    # Preserve Qwen3's tool request
    messages.append(response)

    # Execute the requested tool
    for tool_call in response.tool_calls:

        result = execute_tool(
            tool_call,
            db,
            current_user
        )

        # Send the tool result back to Qwen3
        messages.append({
            "role": "tool",
            "tool_name": tool_call.function.name,
            "content": json.dumps(result, default=str)
        })

    # Generate the final natural-language response
    final_response = ollama.chat(
        model=MODEL_NAME,
        messages=messages
    )

    return final_response.message.content



    






 








