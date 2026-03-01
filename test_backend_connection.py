import requests
import json

print("Testing SAGE Backend Connection on Port 8001...\n")

# Test 1: Root endpoint
try:
    response = requests.get("http://localhost:8001/")
    print("✅ Root endpoint:", response.json())
except Exception as e:
    print("❌ Root endpoint failed:", e)

# Test 2: Test endpoint
try:
    response = requests.get("http://localhost:8001/test-endpoint")
    print("✅ Test endpoint:", response.json())
except Exception as e:
    print("❌ Test endpoint failed:", e)

# Test 3: Login with demo user
try:
    response = requests.post("http://localhost:8001/login-simple", 
                            json={"email": "demo@sage.com", "password": "demo123"})
    print("✅ Login endpoint:", response.json())
    
    if response.status_code == 200:
        user_id = response.json().get("user_id")
        print(f"\n✅ Demo user exists! User ID: {user_id}")
        
        # Test 4: Fetch question
        try:
            response = requests.get(f"http://localhost:8001/next-question-simple/{user_id}")
            print("✅ Next question endpoint works!")
            print(f"   Question topic: {response.json().get('topic')}")
        except Exception as e:
            print("❌ Next question failed:", e)
            
except Exception as e:
    print("❌ Login failed:", e)
    print("\n⚠️  Demo user might not exist. Creating one...")
    
    # Try to create demo user
    try:
        response = requests.post("http://localhost:8001/register-simple",
                                json={
                                    "name": "Demo User",
                                    "email": "demo@sage.com",
                                    "password": "demo123",
                                    "goal_nmci": 0.8
                                })
        print("✅ Demo user created:", response.json())
    except Exception as e:
        print("❌ Failed to create demo user:", e)

print("\n" + "="*50)
print("Backend is running on port 8001" if requests.get("http://localhost:8001/").status_code == 200 else "Backend connection failed")
