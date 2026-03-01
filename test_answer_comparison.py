"""
Test the answer comparison logic
"""

def is_answer_correct(selected, correct):
    """
    Compare user answer with correct answer, handling different formats
    DB format: "B) antagonist" or "C) (pattern shown)"
    User selects: "antagonist" or "(pattern shown)"
    """
    if not selected or not correct:
        return False
    
    selected_clean = selected.strip()
    correct_clean = correct.strip()
    
    # Direct match
    if selected_clean.lower() == correct_clean.lower():
        return True
    
    # Extract answer text from "B) answer" format
    # Correct answer in DB is like "B) antagonist"
    if ')' in correct_clean:
        # Split by ') ' to get the answer part
        parts = correct_clean.split(')', 1)
        if len(parts) == 2:
            answer_text = parts[1].strip()
            # Compare with user selection
            if selected_clean.lower() == answer_text.lower():
                return True
    
    # Check if user selected the option letter (e.g., "B")
    # and correct answer starts with that letter
    if len(selected_clean) <= 2 and correct_clean.startswith(selected_clean.upper()):
        return True
    
    # Fallback: check if selected text is contained in correct answer
    if selected_clean.lower() in correct_clean.lower():
        return True
        
    return False

# Test cases
print("Testing answer comparison logic:")
print("-" * 50)

test_cases = [
    ("antagonist", "B) antagonist", True),
    ("B", "B) antagonist", True),
    ("(pattern shown)", "C) (pattern shown)", True),
    ("wrong answer", "B) antagonist", False),
    ("agnostic", "B) antagonist", False),
    ("ANTAGONIST", "B) antagonist", True),  # Case insensitive
]

for selected, correct, expected in test_cases:
    result = is_answer_correct(selected, correct)
    status = "✓" if result == expected else "✗"
    print(f"{status} Selected: '{selected}' | Correct: '{correct}' | Result: {result} (Expected: {expected})")

print("-" * 50)
print("All tests completed!")
