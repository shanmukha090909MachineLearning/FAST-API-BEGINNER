import ollama

# Step 1: Initialize conversation history
messages = [
    {
        "role": "system",
        "content": "You are a helpful student assistant."
    }
]

# Step 2: Send the first user message
messages.append({
    "role": "user",
    "content": "My name is Shanmmukh."
})

# Step 3: Send conversation to Qwen3
response = ollama.chat(
    model="qwen3:1.7b",
    messages=messages
)

# Step 4: Extract assistant response
assistant_reply = response.message.content

# Step 5: Store assistant response in history
messages.append({
    "role": "assistant",
    "content": assistant_reply
})

print("Qwen3:", assistant_reply)

print("\nConversation History:")
print(messages)
