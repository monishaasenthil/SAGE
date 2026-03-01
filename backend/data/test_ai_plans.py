import requests
import json

# Test the improved AI-powered improvement plan
try:
    response = requests.get("http://localhost:8001/improvement-plan-simple/2")
    print("Status Code:", response.status_code)
    print("Response:")
    data = response.json()
    print(json.dumps(data, indent=2))
    
    # Check if it's using AI-generated content
    if data.get("rag_status") == "AI-powered using real syllabus data":
        print("\n✅ SUCCESS: AI-generated plans based on real syllabus!")
        for area in data.get("improvement_areas", [])[:2]:
            print(f"\n📚 {area['subtopic']}")
            print(f"Priority: {area['priority']}")
            print(f"Plan: {area['study_plan'][:200]}...")
    else:
        print(f"\n⚠️ Status: {data.get('rag_status', 'Unknown')}")
        
except Exception as e:
    print("Error:", e)
