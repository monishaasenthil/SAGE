import os
import sys
import pandas as pd

# Add the project root to Python path
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from backend.database import SessionLocal
from backend.models import Syllabus

def load_syllabus():
    db = SessionLocal()

    # Use the provided syllabus.csv location
    file_path = r"C:\Users\DELL\Downloads\syllabus.csv"

    try:
        df = pd.read_csv(file_path)
        print("✅ Syllabus file found successfully!")
        print("Total syllabus rows:", len(df))
        print("Column names:", df.columns.tolist())
        print("\nFirst few rows:")
        print(df.head())

        # Clear existing syllabus data
        db.query(Syllabus).delete()
        db.commit()

        # Load new syllabus data
        for _, row in df.iterrows():
            entry = Syllabus(
                section_id=row["section_id"],
                section_name=row["section_name"],
                topic=row["topic"],
                subtopic=row["subtopic"],
                gate_weight=0.1,  # Default weight since not in CSV
                recommended_priority="Medium",  # Default priority since not in CSV
                difficulty_level=1  # Default difficulty since not in CSV
            )
            db.add(entry)

        db.commit()
        db.close()

        print("✅ Syllabus loaded successfully!")
        print(f"Loaded {len(df)} syllabus entries")
        
        # Display sample data
        print("\nSample syllabus entries:")
        for i, (_, row) in enumerate(df.head(3).iterrows()):
            print(f"  {i+1}. {row['topic']} - {row['subtopic']} (Section: {row['section_name']})")

    except FileNotFoundError:
        print(f"❌ Error: Syllabus file not found at {file_path}")
        print("Please ensure syllabus.csv exists at the specified location")
        db.close()
        return False
    except Exception as e:
        print(f"❌ Error loading syllabus: {str(e)}")
        db.close()
        return False
    
    return True

if __name__ == "__main__":
    load_syllabus()
