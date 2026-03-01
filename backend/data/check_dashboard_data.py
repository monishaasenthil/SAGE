import requests
import json

# Test dashboard endpoint
try:
    response = requests.get("http://localhost:8001/dashboard-simple/2")
    print("Dashboard Status Code:", response.status_code)
    print("Dashboard Response:")
    print(json.dumps(response.json(), indent=2))
except Exception as e:
    print("Dashboard Error:", e)

print("\n" + "="*50)

# Test improvement plan endpoint
try:
    response = requests.get("http://localhost:8001/improvement-plan-simple/2")
    print("Improvement Status Code:", response.status_code)
    print("Improvement Response:")
    print(json.dumps(response.json(), indent=2))
except Exception as e:
    print("Improvement Error:", e)

print("\n" + "="*50)

# Check what topics exist in database
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..'))

from backend.database import SessionLocal
from backend.models import Question, NMCIState

db = SessionLocal()

# Check all topics in questions
questions = db.query(Question).all()
topics = set(q.topic for q in questions)
print("All topics in questions:")
for topic in sorted(topics):
    print(f"  - {topic}")

# Check NMCI states
nmci_states = db.query(NMCIState).filter(NMCIState.user_id == 2).all()
print(f"\nNMCI states for user 2: {len(nmci_states)}")
for state in nmci_states:
    print(f"  - {state.topic}: NMCI={state.nmci:.3f}")

db.close()
