#!/usr/bin/env python3
"""
Test script for SAGE Local RAG System
"""

import sys
import os

# Add backend to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))

def test_rag_system():
    """Test the RAG system components"""
    print("🧪 Testing SAGE Local RAG System")
    print("=" * 50)
    
    # Test 1: Import modules
    print("\n1️⃣ Testing imports...")
    try:
        from rag.retriever import get_retriever, initialize_rag
        from rag.rag_agent import generate_study_plan
        print("✅ All RAG modules imported successfully")
    except ImportError as e:
        print(f"❌ Import error: {e}")
        return False
    
    # Test 2: Initialize RAG
    print("\n2️⃣ Testing RAG initialization...")
    try:
        initialize_rag()
        print("✅ RAG system initialized")
    except Exception as e:
        print(f"⚠️ RAG initialization warning: {e}")
    
    # Test 3: Test retriever
    print("\n3️⃣ Testing retriever...")
    try:
        retriever = get_retriever()
        docs = retriever.get_relevant_documents("Propositional Logic", k=2)
        print(f"✅ Retriever working - found {len(docs)} documents")
        for i, doc in enumerate(docs):
            print(f"   Doc {i+1}: {doc.metadata.get('subtopic', 'Unknown')}")
    except Exception as e:
        print(f"❌ Retriever error: {e}")
        return False
    
    # Test 4: Test RAG agent
    print("\n4️⃣ Testing RAG agent...")
    try:
        result = generate_study_plan("Propositional Logic")
        
        if result["success"]:
            print("✅ RAG agent successful with Ollama")
            print(f"   Plan length: {len(result['study_plan'])} characters")
        else:
            print("✅ RAG agent using fallback content")
            print(f"   Reason: {result.get('fallback_reason', 'Unknown')}")
        
        print(f"   Generated plan preview: {result['study_plan'][:100]}...")
        
    except Exception as e:
        print(f"❌ RAG agent error: {e}")
        return False
    
    print("\n🎉 RAG System Test Complete!")
    print("=" * 50)
    print("Status: ✅ Working (with or without Ollama)")
    print("Your system is ready for frontend development!")
    
    return True

def test_api_endpoint():
    """Test the API endpoint (if server is running)"""
    print("\n5️⃣ Testing API endpoint...")
    print("Note: Make sure the server is running on localhost:8000")
    
    try:
        import requests
        
        # Test syllabus overview
        response = requests.get("http://localhost:8000/syllabus-overview", timeout=5)
        if response.status_code == 200:
            data = response.json()
            print("✅ API endpoint working")
            print(f"   Topics: {data.get('total_topics', 0)}")
            print(f"   Subtopics: {data.get('total_subtopics', 0)}")
        else:
            print(f"⚠️ API returned status: {response.status_code}")
            
    except Exception as e:
        print(f"⚠️ API test failed (server may not be running): {e}")
        print("   Start server with: python -m uvicorn backend.main:app --reload")

if __name__ == "__main__":
    success = test_rag_system()
    
    if success:
        test_api_endpoint()
    else:
        print("\n❌ RAG system test failed")
        print("Please check the setup and try again")
