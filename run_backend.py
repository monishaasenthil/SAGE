"""
SAGE Backend Server Startup Script
Run this to start the FastAPI backend on port 8000
"""
import sys
import os
import uvicorn

# Add the backend directory to Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'backend'))

if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8001,
        reload=True,
        log_level="info"
    )
