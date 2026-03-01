"""
Create demo user for SAGE application
Run this script to create the demo@sage.com user
"""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'backend'))

from database import SessionLocal
from models import User

def create_demo_user():
    db = SessionLocal()
    
    # Check if demo user already exists
    existing_user = db.query(User).filter(User.email == "demo@sage.com").first()
    
    if existing_user:
        print(f"✓ Demo user already exists!")
        print(f"  User ID: {existing_user.user_id}")
        print(f"  Email: {existing_user.email}")
        print(f"  Password: demo123 (stored as: {existing_user.password})")
        db.close()
        return
    
    # Create demo user with hashed password matching the login logic
    demo_user = User(
        name="Demo User",
        email="demo@sage.com",
        password="hashed_demo123",  # This matches the f"hashed_{password}" format
        goal_nmci=0.8
    )
    
    db.add(demo_user)
    db.commit()
    db.refresh(demo_user)
    
    print("✓ Demo user created successfully!")
    print(f"  User ID: {demo_user.user_id}")
    print(f"  Email: {demo_user.email}")
    print(f"  Password: demo123")
    print(f"  Goal NMCI: {demo_user.goal_nmci}")
    
    db.close()

if __name__ == "__main__":
    create_demo_user()
