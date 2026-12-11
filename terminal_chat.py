
import requests
import getpass

BASE_URL = "http://127.0.0.1:8000"

LOGIN_URL = f"{BASE_URL}/auth/login"
REFRESH_URL = f"{BASE_URL}/auth/refresh"
CHAT_URL = f"{BASE_URL}/ai/chat"

session = requests.Session()


def login():
    print("\n--- Login to Student Management AI ---")

    username = input("Username: ").strip()
    password = getpass.getpass("Password: ")

    response = session.post(
        LOGIN_URL,
        json={
            "username": username,
            "password": password
        },
        timeout=30
    )

    if not response.ok:
        raise RuntimeError(
            f"Login failed: {response.text}"
        )

    data = response.json()

    print(f"\nWelcome, {data['username']}!")
    print(f"Role: {data['role']}")
    print("Authentication successful.")

    return (
        data["access_token"],
        data["refresh_token"]
    )


def refresh_access_token(refresh_token):
    response = session.post(
        REFRESH_URL,
        json={
            "refresh_token": refresh_token
        },
        timeout=30
    )

    if response.status_code == 401:
        return None

    if not response.ok:
        raise RuntimeError(
            f"Token refresh failed: {response.text}"
        )

    return response.json()["access_token"]


def send_message(message, access_token):
    headers = {
        "Authorization": f"Bearer {access_token}"
    }

    return session.post(
        CHAT_URL,
        headers=headers,
        json={"message": message},
        timeout=180
    )


def main():
    try:
        access_token, refresh_token = login()

        print("\nStudent Management AI Agent")
        print("Type 'exit' to quit.\n")

        while True:
            message = input("\nYou: ").strip()

            if message.lower() in ["exit", "quit"]:
                print("AI: Goodbye!")
                break

            if not message:
                continue

            try:
                response = send_message(
                    message,
                    access_token
                )

                # Access token expired
                if response.status_code == 401:

                    print("\nAccess token expired.")
                    print("Refreshing your session...")

                    new_access_token = refresh_access_token(
                        refresh_token
                    )

                    # Refresh token also expired or invalid
                    if new_access_token is None:

                        print("Session expired. Please log in again.")

                        access_token, refresh_token = login()

                    else:
                        access_token = new_access_token

                    # Retry the original chat request
                    response = send_message(
                        message,
                        access_token
                    )

                response.raise_for_status()

                answer = response.json()["answer"]

                print("\nAI:", answer)

            except requests.exceptions.RequestException as error:
                print("\nNetwork error:", error)

            except RuntimeError as error:
                print("\nAuthentication error:", error)
                break

    except (requests.exceptions.RequestException, RuntimeError) as error:
        print("\nUnable to start chatbot:", error)


if __name__ == "__main__":
    main()



