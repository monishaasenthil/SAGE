# ⚡ SAGE Quick Start Guide

## 🎯 Two Simple Steps to Run SAGE

### Step 1: Start Backend (Terminal 1)
```bash
cd c:\Users\DELL\OneDrive\Desktop\SAGE
python run_backend.py
```
**Expected Output:**
```
INFO:     Uvicorn running on http://0.0.0.0:8000 (Press CTRL+C to quit)
INFO:     Started reloader process
```

### Step 2: Start Frontend (Terminal 2)
```bash
cd c:\Users\DELL\OneDrive\Desktop\SAGE\sage-frontend
npm start
```
**Expected Output:**
```
Compiled successfully!
You can now view sage-frontend in the browser.
Local: http://localhost:3000
```

### Step 3: Access Application
Open browser: **http://localhost:3000**

---

## 🔐 Login Credentials
**Email:** demo@sage.com  
**Password:** demo123

---

## ✅ Verified Configuration

### Port Configuration ✓
- Backend: Port **8000** ✓
- Frontend: Port **3000** ✓
- API Endpoint: `http://127.0.0.1:8000` ✓

### API Endpoints Verified ✓
All frontend calls match backend endpoints:
- `/login-simple` ✓
- `/register-simple` ✓
- `/next-question-simple/{user_id}` ✓
- `/submit-answer-simple` ✓
- `/global-nmci/{user_id}` ✓
- `/topic-nmci/{user_id}` ✓
- `/readiness-gap/{user_id}` ✓
- `/nmci-history/{user_id}` ✓
- `/session-stats/{user_id}` ✓
- `/improvement-plan-simple/{user_id}` ✓

### Dependencies ✓
- Python: uvicorn, fastapi, sqlalchemy ✓
- Node: react, axios, react-router-dom ✓

---

## 🚨 Troubleshooting

**Backend Error?**
```bash
# Check if port 8000 is in use
netstat -ano | findstr :8000
# Install dependencies
pip install -r requirements.txt
```

**Frontend Error?**
```bash
# Install dependencies
cd sage-frontend
npm install
```

**Can't connect?**
- Verify backend shows: `Uvicorn running on http://0.0.0.0:8000`
- Verify frontend shows: `Local: http://localhost:3000`
- Check browser console for errors (F12)

---

## 📚 Full Documentation
See `START_APPLICATION.md` for detailed information.
