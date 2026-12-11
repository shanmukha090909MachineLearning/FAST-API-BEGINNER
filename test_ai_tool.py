from ai_agent_package import ask_qwen3

messages = [
    {
        "role": "system",
        "content": (
            "You are a Student Management AI Assistant. "
            "When a student asks to see their own profile, "
            "use the get_my_student_profile tool. "
            "Do not invent student information."
        )
    },
    {
        "role": "user",
        "content": "Show me my student profile."
    }
]

response = ask_qwen3(messages)

print("Qwen3 response:")
print(response)

print("\nTool calls:")
print(response.tool_calls)
