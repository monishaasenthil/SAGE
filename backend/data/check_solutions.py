import pandas as pd
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..'))

from backend.database import SessionLocal
from backend.models import Question

# Check if solutions exist in database
db = SessionLocal()

# Get first 5 questions and check their solutions
questions = db.query(Question).limit(5).all()

print("Checking solutions in database:")
print("=" * 50)

for i, q in enumerate(questions, 1):
    print(f"\nQuestion {i}:")
    print(f"ID: {q.question_id}")
    print(f"Topic: {q.topic}")
    print(f"Question: {q.question_text[:100]}...")
    print(f"Correct Answer: '{q.correct_answer}'")
    print(f"Solution: '{q.solution[:100] if q.solution else 'EMPTY'}...'")

db.close()

# Also check the Excel file directly
print("\n" + "=" * 50)
print("Checking Excel file:")

try:
    df = pd.read_excel(os.path.join(os.path.dirname(__file__), "questions.xlsx"))
    print(f"Total rows in Excel: {len(df)}")
    print(f"Columns: {df.columns.tolist()}")
    
    print("\nSample solutions from Excel:")
    for i, row in df.head(3).iterrows():
        print(f"Row {i}: Solution = '{row.get('SOLUTION', 'NO COLUMN')}'")
        
except Exception as e:
    print(f"Error reading Excel: {e}")
