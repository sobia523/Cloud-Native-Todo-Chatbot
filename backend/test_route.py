import requests

def test_messages_route():
    # Attempt to get messages for id 10
    url = "http://localhost:8000/api/conversations/10/messages"
    print(f"Testing URL: {url}")
    try:
        response = requests.get(url)
        print(f"Status Code: {response.status_code}")
        print(f"Response: {response.text}")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    test_messages_route()
