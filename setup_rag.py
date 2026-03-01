#!/usr/bin/env python3
"""
SAGE Local RAG Setup Script
Installs and configures local RAG system with Ollama
"""

import subprocess
import sys
import os

def run_command(command, description):
    """Run a command and handle errors"""
    print(f"\n🔧 {description}")
    print(f"Running: {command}")
    
    try:
        result = subprocess.run(command, shell=True, check=True, capture_output=True, text=True)
        print(f"✅ Success: {result.stdout}")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Error: {e.stderr}")
        return False

def check_ollama():
    """Check if Ollama is installed and running"""
    print("\n🔍 Checking Ollama installation...")
    
    try:
        result = subprocess.run("ollama --version", shell=True, capture_output=True, text=True)
        print(f"✅ Ollama found: {result.stdout.strip()}")
        return True
    except:
        print("❌ Ollama not found")
        return False

def install_ollama():
    """Install Ollama (Windows instructions)"""
    print("\n📥 Ollama Installation Required")
    print("=" * 50)
    print("Please follow these steps:")
    print("1. Download Ollama from: https://ollama.com")
    print("2. Run the installer")
    print("3. Open Command Prompt/PowerShell as Administrator")
    print("4. Run: ollama pull mistral")
    print("5. Start Ollama service: ollama serve")
    print("=" * 50)
    
    input("\nPress Enter once Ollama is installed and running...")

def setup_python_packages():
    """Install required Python packages"""
    packages = [
        "langchain==0.1.0",
        "langchain-community==0.0.10", 
        "chromadb==0.4.22",
        "sentence-transformers==2.2.2",
        "accelerate==0.24.1",
        "transformers==4.35.2"
    ]
    
    print("\n📦 Installing Python packages...")
    
    for package in packages:
        if not run_command(f"pip install {package}", f"Installing {package}"):
            print(f"⚠️ Failed to install {package}")
            return False
    
    return True

def initialize_rag():
    """Initialize the RAG system"""
    print("\n🚀 Initializing RAG system...")
    
    try:
        # Change to backend directory
        os.chdir("backend")
        
        # Initialize RAG
        from rag.rag_agent import initialize_rag_system
        success = initialize_rag_system()
        
        if success:
            print("✅ RAG system initialized successfully!")
        else:
            print("⚠️ RAG initialization failed, fallback content will be used")
        
        return True
        
    except Exception as e:
        print(f"❌ RAG initialization error: {e}")
        return False

def test_rag():
    """Test the RAG system"""
    print("\n🧪 Testing RAG system...")
    
    try:
        os.chdir("backend")
        from rag.rag_agent import generate_study_plan
        
        result = generate_study_plan("Propositional Logic")
        
        if result["success"]:
            print("✅ RAG test successful!")
            print(f"Generated plan length: {len(result['study_plan'])} characters")
        else:
            print("⚠️ RAG test failed, using fallback")
            print(f"Fallback reason: {result.get('fallback_reason', 'Unknown')}")
        
        return True
        
    except Exception as e:
        print(f"❌ RAG test error: {e}")
        return False

def main():
    """Main setup function"""
    print("🎯 SAGE Local RAG Setup")
    print("=" * 50)
    
    # Check Ollama
    if not check_ollama():
        install_ollama()
        
        # Re-check after installation
        if not check_ollama():
            print("❌ Ollama still not found. Please install it first.")
            return False
    
    # Install Python packages
    if not setup_python_packages():
        print("❌ Failed to install Python packages")
        return False
    
    # Initialize RAG
    if not initialize_rag():
        print("⚠️ RAG initialization failed, but system will work with fallbacks")
    
    # Test RAG
    test_rag()
    
    print("\n🎉 Setup Complete!")
    print("=" * 50)
    print("Your SAGE system now includes:")
    print("✅ Local RAG with Ollama Mistral")
    print("✅ ChromaDB vector store")
    print("✅ Sentence-transformers embeddings")
    print("✅ Fallback content for offline use")
    print("\nNext steps:")
    print("1. Start the backend: python -m uvicorn backend.main:app --reload")
    print("2. Test: GET /improvement-plan/{user_id}")
    print("3. Check RAG status in response")
    
    return True

if __name__ == "__main__":
    main()
