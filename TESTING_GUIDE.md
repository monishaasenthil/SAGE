# 🧪 SAGE Testing Guide - Login Flow Debugging

## ✅ Fixes Applied

### 1. **Enhanced Login Component**
- Added console logging for all login steps
- Validates `user_id` exists in response before storing
- Converts `user_id` to string before storing in localStorage
- Better error messages

### 2. **Enhanced All Protected Pages** (Dashboard, Test, Improvement)
- Added console logging to show user_id on page load
- Validates user_id is not "undefined" or "null" string
- Clears localStorage and redirects to login if invalid
- Better error handling

### 3. **Enhanced Navbar**
- Shows warning if user_id is "undefined"
- Logs user_id status for debugging

## 🔍 How to Test the Login Flow

### Step 1: Clear Browser Data
1. Open browser DevTools (F12)
2. Go to **Application** tab → **Local Storage**
3. Clear all items or delete `user_id` and `token`
4. Refresh the page

### Step 2: Open Console
1. Keep DevTools open
2. Go to **Console** tab
3. You'll see all logs prefixed with emojis:
   - 🔐 = Login events
   - 📊 = Dashboard events
   - 📝 = Test page events
   - 📚 = Improvement page events
   - 🧭 = Navbar events

### Step 3: Test Login
1. Go to `http://localhost:3000`
2. Enter credentials:
   - **Email**: `demo@sage.com`
   - **Password**: `demo123`
3. Click **Login**

### Step 4: Check Console Output
You should see:
```
🔐 Attempting login with: { email: "demo@sage.com" }
🔐 Login response: { access_token: "token_2", user_id: 2, message: "..." }
🔐 Stored user_id: 2
🔐 Stored token: token_2
🧭 Navbar - user_id: 2
📊 Dashboard - user_id from localStorage: 2
```

### Step 5: Verify Dashboard Loads
- Dashboard should load without errors
- You should see "User ID: 2" in the navbar
- All charts and data should load

### Step 6: Test Other Pages
- Click **Test** - should load questions
- Click **Study Plan** - should load improvement data
- Check console for any errors

## 🚨 Common Issues & Solutions

### Issue 1: "User ID: undefined" in Navbar
**Cause**: Login didn't store user_id properly
**Solution**: 
- Check console for login errors
- Verify backend is running on port 8000
- Check Network tab for API response

### Issue 2: "No questions available" / "Error Loading Dashboard"
**Cause**: user_id is undefined or invalid
**Solution**:
- Clear localStorage (Application → Local Storage → Clear All)
- Login again
- Check console logs

### Issue 3: API Errors (Network tab shows 404/500)
**Cause**: Backend not running or wrong port
**Solution**:
- Verify backend is running: `http://localhost:8000`
- Check backend terminal for errors
- Restart backend if needed

### Issue 4: CORS Errors
**Cause**: Frontend can't connect to backend
**Solution**:
- Backend CORS is already configured for all origins
- Check if backend is actually running
- Verify API baseURL is `http://127.0.0.1:8000`

## 📋 Backend Verification

### Test Backend Directly
```bash
# Test backend is running
curl http://localhost:8000

# Test login endpoint
python test_login.py
```

Expected output:
```
✓ Login successful!
  User ID: 2
  Token: token_2
```

## 🔧 Quick Fixes

### Reset Everything
```bash
# Terminal 1 - Restart Backend
cd c:\Users\DELL\OneDrive\Desktop\SAGE
python run_backend.py

# Terminal 2 - Restart Frontend
cd c:\Users\DELL\OneDrive\Desktop\SAGE\sage-frontend
npm start
```

### Clear Browser State
1. F12 → Application → Local Storage → Clear All
2. F12 → Application → Session Storage → Clear All
3. Refresh page (Ctrl+R)

### Check Demo User Exists
```bash
python create_demo_user.py
```

Should show:
```
✓ Demo user already exists!
  User ID: 2
  Email: demo@sage.com
```

## 📊 What to Look For

### ✅ Success Indicators
- Console shows all 🔐 login steps
- user_id is a number (e.g., "2")
- Dashboard loads with data
- Navbar shows "User ID: 2"
- No red errors in console

### ❌ Failure Indicators
- Console shows red errors
- user_id is "undefined" or "null"
- Pages show "Error Loading..."
- Network tab shows failed requests (red)
- Redirects back to login immediately

## 🎯 Next Steps After Testing

1. **If login works**: Test all features (questions, dashboard, study plan)
2. **If login fails**: Share console output and network tab screenshots
3. **If API fails**: Check backend terminal for errors

---

**Note**: All pages now have extensive console logging. Keep DevTools open while testing to see exactly what's happening at each step.
