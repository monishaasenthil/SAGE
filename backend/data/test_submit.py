import requests
import json

# Test the submit endpoint
payload = {
    "user_id": 2,
    "question_id": 237,
    "selected_answer": "100 KB",  # Wrong answer to test solution
    "confidence": 0.5,
    "response_time": 10.0
}

try:
    response = requests.post("http://localhost:8001/submit-answer-simple", json=payload)
    print("Status Code:", response.status_code)
    print("Response:", json.dumps(response.json(), indent=2))
except Exception as e:
    print("Error:", e)
