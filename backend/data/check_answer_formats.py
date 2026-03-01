import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..'))

from backend.database import SessionLocal
from backend.models import Question

# Check how answers are stored in the database
db = SessionLocal()

questions = db.query(Question).limit(10).all()

print("Checking answer formats in database:")
print("=" * 60)

for i, q in enumerate(questions, 1):
    print(f"\nQuestion {i}:")
    print(f"ID: {q.question_id}")
    print(f"Topic: {q.topic}")
    print(f"Options: {q.options}")
    print(f"Correct Answer: '{q.correct_answer}'")
    print(f"Solution: {q.solution[:50] if q.solution else 'EMPTY'}...")
    
    # Parse options to see what user would select
    if q.options and not q.options.contains('(Numerical'):
        # Parse options like "A) opt1 B) opt2 C) opt3 D) opt4"
        parts = q.options.split()
        for part in parts:
            if part.endswith(')') and len(part) <= 3:
                print(f"  User could select: '{part}'")

db.close()
