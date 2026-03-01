import pandas as pd
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..'))

from backend.database import SessionLocal
from backend.models import Question

def load_questions():
    db = SessionLocal()

    df = pd.read_excel(os.path.join(os.path.dirname(__file__), "questions.xlsx"))

    print("Total rows in Excel:", len(df))

    for _, row in df.iterrows():
        question = Question(
            topic=str(row["TOPIC"]),
            question_text=str(row["QUESTION"]),
            options=str(row["OPTIONS"]),
            correct_answer=str(row["CORRECT ANSWER"]),
            solution=str(row["SOLUTION"]),
            difficulty=1,
            weight=1.0
        )
        db.add(question)

    db.commit()
    db.close()

    print(" Questions loaded successfully!")
    print("✅ Questions loaded successfully!")

if __name__ == "__main__":
    load_questions()