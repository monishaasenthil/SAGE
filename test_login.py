"""
Test the login endpoint directly
"""
import requests
import json

def test_login():
    url = "http://localhost:8000/login-simple"
    
    # Test with demo credentials
    payload = {
        "email": "demo@sage.com",
        "password": "demo123"
    }
    
    print("Testing login endpoint...")
    print(f"URL: {url}")
    print(f"Payload: {json.dumps(payload, indent=2)}")
    print("-" * 50)
    
    try:
        response = requests.post(url, json=payload)
        print(f"Status Code: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}")
        
        if response.status_code == 200:
            data = response.json()
            if "user_id" in data and "access_token" in data:
                print("\n✓ Login successful!")
                print(f"  User ID: {data['user_id']}")
                print(f"  Token: {data['access_token']}")
                return True
            else:
                print("\n✗ Login response missing required fields")
                return False
        else:
            print("\n✗ Login failed")
            return False
            
    except requests.exceptions.ConnectionError:
        print("\n✗ Cannot connect to backend. Is it running on port 8000?")
        return False
    except Exception as e:
        print(f"\n✗ Error: {str(e)}")
        return False

if __name__ == "__main__":
    test_login()
