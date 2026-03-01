import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..'))

from backend.database import SessionLocal
from backend.models import Question

# Check specific question
db = SessionLocal()

# Check question ID 237 (the one we got)
question = db.query(Question).filter(Question.question_id == 237).first()

if question:
    print(f"Question ID: {question.question_id}")
    print(f"Topic: {question.topic}")
    print(f"Question: {question.question_text}")
    print(f"Options: {question.options}")
    print(f"Correct Answer: '{question.correct_answer}'")
    print(f"Solution: '{question.solution}'")
else:
    print("Question 237 not found")

# Also check for numerical questions
print("\n" + "="*50)
print("Checking numerical questions:")

numerical_questions = db.query(Question).filter(
    Question.options.contains('(Numerical')
).limit(3).all()

for i, q in enumerate(numerical_questions, 1):
    print(f"\nNumerical Question {i}:")
    print(f"ID: {q.question_id}")
    print(f"Topic: {q.topic}")
    print(f"Question: {q.question_text[:80]}...")
    print(f"Correct Answer: '{q.correct_answer}'")
    print(f"Solution: '{q.solution[:80] if q.solution else 'EMPTY'}...'")

db.close()
