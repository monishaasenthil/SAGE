# 🚀 SAGE Application Startup Guide

## Port Configuration Summary

- **Backend (FastAPI)**: `http://localhost:8000`
- **Frontend (React)**: `http://localhost:3000`
- **Frontend API calls**: Points to `http://127.0.0.1:8000`

## Prerequisites

1. **Python 3.8+** with virtual environment
2. **Node.js 14+** and npm
3. All dependencies installed

---

## 🔧 Step 1: Start the Backend (Port 8000)

### Option A: Using the startup script (Recommended)
```bash
# From the SAGE root directory
python run_backend.py
```

### Option B: Using uvicorn directly
```bash
# From the SAGE root directory
uvicorn backend.main:app --host 0.0.0.0 --port 8000 --reload
```

### Verify Backend is Running
Open browser: `http://localhost:8000`
You should see: `{"message": "SAGE Backend Running "}`

Test endpoint: `http://localhost:8000/test-endpoint`

---

## 🎨 Step 2: Start the Frontend (Port 3000)

### First time setup (if not done):
```bash
cd sage-frontend
npm install
```

### Start React development server:
```bash
cd sage-frontend
npm start
```

The frontend will automatically open at `http://localhost:3000`

---

## 📦 Alternative: Build and Serve Production Frontend

### Build the React app:
```bash
cd sage-frontend
npm run build
```

### Serve with Node.js (using serve.js):
```bash
# From SAGE root directory
node serve.js
```

This serves the built frontend on port 3000 and expects backend on port 8000.

---

## 🧪 Testing the Application

### 1. Test Backend Connection
```bash
python test_backend_connection.py
```

### 2. Login with Demo Account
- **Email**: `demo@sage.com`
- **Password**: `demo123`

### 3. Available Routes
- `/` - Login page
- `/register` - Registration page
- `/dashboard` - Learning analytics dashboard
- `/test` - Question answering interface
- `/improvement` - AI-powered study plan

---

## 🔍 Troubleshooting

### Backend won't start
- Ensure virtual environment is activated
- Check if port 8000 is already in use: `netstat -ano | findstr :8000`
- Verify all dependencies: `pip install -r requirements.txt`

### Frontend can't connect to backend
- Verify backend is running on port 8000
- Check `sage-frontend/src/api/api.js` - should point to `http://127.0.0.1:8000`
- Check browser console for CORS errors

### Database errors
- Database file: `sage.db` (SQLite)
- Reset if needed: Delete `sage.db` and restart backend (will recreate)

### Port conflicts
- Backend must be on **8000**
- Frontend must be on **3000**
- Don't change these without updating both frontend API config and backend

---

## 📊 Quick Start Commands

### Terminal 1 (Backend):
```bash
cd c:\Users\DELL\OneDrive\Desktop\SAGE
python run_backend.py
```

### Terminal 2 (Frontend):
```bash
cd c:\Users\DELL\OneDrive\Desktop\SAGE\sage-frontend
npm start
```

### Access Application:
Open browser to `http://localhost:3000`

---

## 🔐 Demo Credentials

**Email**: demo@sage.com  
**Password**: demo123

---

## 📝 Notes

- Backend uses FastAPI with auto-reload enabled
- Frontend uses React development server with hot reload
- CORS is configured to allow all origins for development
- Database is SQLite (sage.db) - no separate DB server needed
