import os

from dotenv import load_dotenv
from openai import OpenAI

# Load environment variables
load_dotenv()

# Read API key
api_key = os.getenv("OPENAI_API_KEY")

if not api_key:
    raise ValueError("OpenAI API key not found!")

# Initialize OpenAI client
client = OpenAI(api_key=api_key)





# Intail Request to OpenAI APi

response = client.responses.create(
    model="gpt-5.5",

    instructions="""
    You are a Student Management Assistant.

    Your responsibilities:
    1. Answer student-related questions.
    2. Explain student information clearly.
    3. Never invent student records.
    4. Never modify student information.
    5. Respect user privacy and authorization.

    If you don't know an answer, say so clearly.

    "Use get_student_by_id when an admin requests one specific "
    "student using a student ID. "
    "Use get_all_students only when an admin requests all students. "
     "Never use get_all_students when the user asks for one specific student."
    """,

    input="What are your responsibilities?"
)

print(response.output_text)
