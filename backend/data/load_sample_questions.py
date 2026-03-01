import os
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from backend.database import SessionLocal
from backend.models import Question

def load_sample_questions():
    """Load sample questions for testing"""
    db = SessionLocal()
    
    # Clear existing questions
    db.query(Question).delete()
    db.commit()
    
    sample_questions = [
        {
            "question_id": 1,
            "topic": "Discrete Mathematics",
            "subtopic": "Propositional Logic",
            "question_text": "What is the truth value of the proposition: (P ∧ Q) → P?",
            "options": "A) True\nB) False\nC) Cannot be determined\nD) Sometimes true",
            "correct_answer": "A",
            "solution": "This is a tautology. If P ∧ Q is true, then P must be true.",
            "difficulty": 1,
            "weight": 1.0
        },
        {
            "question_id": 2,
            "topic": "Discrete Mathematics", 
            "subtopic": "First Order Logic",
            "question_text": "Which of the following represents 'All students are smart' in first-order logic?",
            "options": "A) ∀x(Student(x) → Smart(x))\nB) ∃x(Student(x) ∧ Smart(x))\nC) ∀x(Student(x) ∧ Smart(x))\nD) ∃x(Student(x) → Smart(x))",
            "correct_answer": "A",
            "solution": "∀x(Student(x) → Smart(x)) means for all x, if x is a student then x is smart.",
            "difficulty": 2,
            "weight": 1.0
        },
        {
            "question_id": 3,
            "topic": "Algorithms",
            "subtopic": "Time Complexity Analysis",
            "question_text": "What is the time complexity of binary search?",
            "options": "A) O(n)\nB) O(log n)\nC) O(n log n)\nD) O(1)",
            "correct_answer": "B",
            "solution": "Binary search divides the search space in half each iteration, giving O(log n) complexity.",
            "difficulty": 1,
            "weight": 1.0
        },
        {
            "question_id": 4,
            "topic": "Programming & Data Structures",
            "subtopic": "Binary Search Trees",
            "question_text": "In a BST, what is the inorder traversal of nodes with values 10, 5, 15, 3, 7, 12, 18?",
            "options": "A) 10, 5, 15, 3, 7, 12, 18\nB) 3, 5, 7, 10, 12, 15, 18\nC) 18, 15, 12, 10, 7, 5, 3\nD) 10, 5, 3, 7, 15, 12, 18",
            "correct_answer": "B",
            "solution": "Inorder traversal of BST visits nodes in ascending order: left, root, right.",
            "difficulty": 2,
            "weight": 1.0
        },
        {
            "question_id": 5,
            "topic": "Discrete Mathematics",
            "subtopic": "Sets Relations Functions",
            "question_text": "If A = {1, 2, 3} and B = {2, 3, 4}, what is A ∩ B?",
            "options": "A) {1, 2, 3, 4}\nB) {2, 3}\nC) {1, 4}\nD) ∅",
            "correct_answer": "B",
            "solution": "Intersection A ∩ B contains elements common to both sets: {2, 3}.",
            "difficulty": 1,
            "weight": 1.0
        }
    ]
    
    for q_data in sample_questions:
        question = Question(**q_data)
        db.add(question)
    
    db.commit()
    db.close()
    
    print(f"✅ Loaded {len(sample_questions)} sample questions")

if __name__ == "__main__":
    load_sample_questions()
