import requests
import json

base_url = "http://localhost:8000/api"
email = "test@example.com"
password = "password123"
name = "Test User"

def verify_chat():
    try:
        # 1. Register
        print(f"1. Registering user {email}...")
        reg_response = requests.post(f"{base_url}/auth/register", json={
            "email": email,
            "password": password,
            "name": name
        })
        
        if reg_response.status_code == 201:
            print("Registration successful")
        elif reg_response.status_code == 400 or "already registered" in reg_response.text:
            print("User already exists, proceeding to login...")
        else:
            print(f"Registration warning (attempting login anyway): {reg_response.status_code} - {reg_response.text}")

        # 2. Login
        print("2. Logging in...")
        login_response = requests.post(f"{base_url}/auth/login", params={
            "email": email,
            "password": password
        })
        
        if login_response.status_code != 200:
            print(f"Login failed: {login_response.text}")
            return
            
        if login_response.status_code != 200:
            print(f"Login failed: {login_response.text}")
            return
            
        token_data = login_response.json()
        print(f"Login Response keys: {token_data.keys()}")
        if "data" in token_data:
            access_token = token_data["data"]["access_token"]
        else:
            access_token = token_data["access_token"]
        print(f"Got access token: {access_token[:20]}...")

        # 3. Get User ID (Me)
        print("3. Getting user ID...")
        me_response = requests.get(f"{base_url}/auth/me", headers={
            "Authorization": f"Bearer {access_token}"
        })
        user_data = me_response.json()
        user_id = user_data["id"]
        print(f"User ID: {user_id}")

        # 4. Chat
        chat_url = f"{base_url}/{user_id}/chat"
        payload = {
            "message": "Add buy milk to my tasks",
            "conversation_id": None
        }
        headers = {
            "accept": "application/json",
            "Content-Type": "application/json",
            "Authorization": f"Bearer {access_token}"
        }

        print(f"4. Sending POST request to {chat_url}...")
        response = requests.post(chat_url, json=payload, headers=headers)
        
        print(f"Status Code: {response.status_code}")
        if response.status_code == 200:
            print("Response received successfully!")
            print(json.dumps(response.json(), indent=2))
            print("\n✅ Chat API Verification SUCCESSFUL")
        else:
            print(f"Error: {response.text}")
            print("\n❌ Chat API Verification FAILED")

    except Exception as e:
        print(f"Exception checking API: {e}")

if __name__ == "__main__":
    verify_chat()
