
import ollama

# 1. Sample student information
student = {
    "student_id": 105,
    "name": "Jhony Deep",
    "course": "Computer Science",
    "department": "CSE",
    "year": "3rd Year"
}

# 2. Define the AI assistant's instructions


system_prompt = f"""
You are a Student Management Assistant.

IMPORTANT:
You already have the student's information.
Do not ask the student to provide it again.

Student information:
ID: {student['student_id']}
Name: {student['name']}
Course: {student['course']}
Department: {student['department']}
Year: {student['year']}

When the student asks about their details,
answer directly using the information above.

Never invent missing information.
If a field is not provided, say it is unavailable.
"""


# 3. Initialize conversation history
messages = [
    {
        "role": "system",
        "content": system_prompt
    }
]

print("Student Management AI Assistant")
print("Type 'exit' to stop the conversation.")

# 4. Continuous conversation
while True:

    user_input = input("\nStudent: ")

    if user_input.lower() == "exit":
        print("Assistant: Goodbye!")
        break

    # Add user message to history
    messages.append({
        "role": "user",
        "content": user_input
    })

    # Send conversation to Qwen3
    response = ollama.chat(
        model="qwen3:1.7b",
        messages=messages,
        options = {
            "temperature":0
        }
    )

    # Extract assistant response
    assistant_reply = response.message.content

    # Store assistant response
    messages.append({
        "role": "assistant",
        "content": assistant_reply
    })

    print("\nAssistant:", assistant_reply)

