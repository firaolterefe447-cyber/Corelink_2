# 🧪 Local Testing Guide - Core_Link Next.js + Django

Complete step-by-step guide to test the entire platform locally on your PC.

---

## 📋 Prerequisites

Before starting, ensure you have:

### Backend (Django)
- ✅ Python 3.9+ installed
- ✅ Virtual environment (`venv` folder exists)
- ✅ Existing Django project with data

### Frontend (Next.js)
- ✅ Node.js 18+ installed
- ✅ npm or yarn package manager

### Check installations:
```bash
# Check Python
python --version

# Check Node.js
node --version

# Check npm
npm --version
```

---

## 🚀 Step 1: Backend Setup (Django)

### 1.1 Activate Virtual Environment

**Windows:**
```cmd
C:\Users\city\Core_Link> venv\Scripts\activate
```

**Mac/Linux:**
```bash
source venv/bin/activate
```

You should see `(venv)` in your terminal prompt.

### 1.2 Install API Dependencies

```bash
pip install djangorestframework djangorestframework-simplejwt django-cors-headers
```

Or use the requirements file:
```bash
pip install -r requirements_api.txt
```

### 1.3 Update Django Settings

Add to `config/settings.py`:

```python
INSTALLED_APPS = [
    # ... your existing apps ...
    
    # API Framework
    'rest_framework',
    'corsheaders',
    'rest_framework_simplejwt.token_blacklist',
    
    # Your apps with API
    'accounts',
    'profiles',
    'workspace',
    'network',
    'opportunities',
]

MIDDLEWARE = [
    'corsheaders.middleware.CorsMiddleware',  # Add at the TOP
    # ... your existing middleware ...
]

# Import REST Framework settings
from .rest_settings import REST_FRAMEWORK, SIMPLE_JWT

# CORS settings (for local development)
CORS_ALLOW_ALL_ORIGINS = True  # Only for development!
CORS_ALLOW_CREDENTIALS = True
```

### 1.4 Update URL Configuration

Edit `config/urls.py` and add:

```python
from django.urls import path, include

urlpatterns = [
    # ... your existing URLs ...
    
    # API Endpoints
    path('api/', include('config.api_urls')),
]
```

### 1.5 Run Migrations

```bash
python manage.py migrate
```

### 1.6 Create a Superuser (for testing)

```bash
python manage.py createsuperuser
```

Enter email, password when prompted.

### 1.7 Start Django Server

```bash
python manage.py runserver
```

Django will start at: **http://127.0.0.1:8000**

Keep this terminal open!

---

## ⚛️ Step 2: Frontend Setup (Next.js)

### 2.1 Open New Terminal

Don't close the Django terminal! Open a **new** terminal/command prompt.

### 2.2 Navigate to Frontend

```cmd
cd C:\Users\city\Core_Link\frontend
```

### 2.3 Install Dependencies

```bash
npm install
```

This will install:
- Next.js 14
- React 18
- TypeScript
- Tailwind CSS
- Axios
- Zustand
- Lucide React icons
- JWT Decode
- And more...

### 2.4 Create Environment File

Create a file named `.env.local` in the `frontend` folder:

```env
NEXT_PUBLIC_API_URL=http://127.0.0.1:8000/api
```

**Windows users:** You can create this file with:
```cmd
echo NEXT_PUBLIC_API_URL=http://127.0.0.1:8000/api > .env.local
```

### 2.5 Start Next.js Development Server

```bash
npm run dev
```

Next.js will start at: **http://localhost:3000**

You should see:
```
ready started server on 0.0.0.0:3000, url: http://localhost:3000
```

---

## 🧪 Step 3: Testing the Platform

### 3.1 Test Backend API

Open browser and test these endpoints:

```
http://127.0.0.1:8000/api/auth/token/     (Should show DRF page)
http://127.0.0.1:8000/api/accounts/me/  (Should show 401 or profile if logged in)
http://127.0.0.1:8000/api/profiles/expert/dashboard/  (Expert dashboard data)
```

### 3.2 Test Authentication

**Option A: Using Django Admin**
1. Go to: http://127.0.0.1:8000/admin/
2. Login with superuser credentials
3. Verify you can see all models

**Option B: Using API Directly**

Test with curl or Postman:

```bash
# Get token
curl -X POST http://127.0.0.1:8000/api/auth/token/ \
  -H "Content-Type: application/json" \
  -d '{"email":"your-email@test.com","password":"your-password"}'
```

You should get:
```json
{
  "access": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "refresh": "eyJ0eXAiOiJKV1QiLCJhbGc..."
}
```

### 3.3 Test Frontend

1. **Open:** http://localhost:3000
2. **You should see:** Redirect to `/login` page
3. **Login page:** Should show Core_Link branding

**Test Login Flow:**
1. Enter your superuser email and password
2. Click "Sign In"
3. Should redirect based on role:
   - Expert → `/expert`
   - Visionary → `/visionary`
   - Founder → `/founder`

**Test Dashboard:**
- Check navigation (floating pill on desktop)
- Check mobile view (resize browser to < 768px)
- Test all navigation links

### 3.4 Test API Integration

**Check browser console (F12 → Console):**
- Look for any CORS errors
- Look for 401/403 errors
- Network tab should show successful API calls

---

## 🔧 Step 4: Common Issues & Fixes

### Issue 1: CORS Error

**Error:**
```
Access to XMLHttpRequest at 'http://127.0.0.1:8000/api/...' 
from origin 'http://localhost:3000' has been blocked by CORS policy
```

**Fix:**
Ensure `config/settings.py` has:
```python
CORS_ALLOW_ALL_ORIGINS = True
```

And restart Django server.

### Issue 2: Cannot Connect to Backend

**Error:**
```
Network Error
ERR_CONNECTION_REFUSED
```

**Fix:**
1. Check Django is running: http://127.0.0.1:8000
2. Check `.env.local` has correct URL: `NEXT_PUBLIC_API_URL=http://127.0.0.1:8000/api`
3. Restart Next.js: `Ctrl+C` then `npm run dev`

### Issue 3: 401 Unauthorized

**Error:**
```
401 Unauthorized on API calls
```

**Fix:**
1. Check you're logged in
2. Check token is not expired
3. Try logging out and back in

### Issue 4: Module Not Found

**Error:**
```
Module not found: Can't resolve 'lucide-react'
```

**Fix:**
```bash
cd frontend
npm install
```

### Issue 5: Database Locked (SQLite)

**Error:**
```
database is locked
```

**Fix:**
Close all Django admin pages, restart Django server.

---

## 🎯 Step 5: Full Platform Testing Checklist

### Authentication
- [ ] Register new account
- [ ] Login with existing account
- [ ] Forgot password flow
- [ ] Token refresh (stay on page for 5+ minutes)
- [ ] Logout functionality

### Expert Dashboard (`/expert`)
- [ ] View teams
- [ ] Create team button works
- [ ] View preferences
- [ ] Add preference button works
- [ ] View opportunities
- [ ] Post opportunity button works
- [ ] Company workspace shows (if applicable)

### Visionary Dashboard (`/visionary`)
- [ ] View teams
- [ ] View learning targets
- [ ] View growth logs
- [ ] View network requests
- [ ] Company workspace shows (if applicable)

### Founder Dashboard (`/founder`)
- [ ] View companies
- [ ] View stats
- [ ] View vision statement
- [ ] Company management links work

### Network (`/network`)
- [ ] Search functionality
- [ ] Filter by role (Expert/Visionary)
- [ ] People cards display
- [ ] Click person → public profile
- [ ] Community posts show

### Opportunities (`/opportunities`)
- [ ] All opportunities tab
- [ ] My posts tab
- [ ] My applications tab
- [ ] Job cards display
- [ ] Apply to job button

### Navigation
- [ ] Desktop: Floating pill navigation
- [ ] Mobile: Bottom navigation (resize window)
- [ ] All links work
- [ ] Active state highlighted

### Mobile Responsive
- [ ] Test on mobile device or DevTools mobile view
- [ ] Bottom navigation visible
- [ ] Cards stack properly
- [ ] Text readable
- [ ] Touch targets large enough

---

## 📊 Step 6: Performance Testing

### Check Bundle Size
```bash
cd frontend
npm run build
```

Look for:
- First Load JS size (should be < 200KB)
- No red warnings

### Lighthouse Score
1. Open http://localhost:3000
2. Open DevTools → Lighthouse tab
3. Run audit (Mobile)
4. Check scores:
   - Performance: Should be 90+
   - Accessibility: Should be 90+
   - SEO: Should be 100

---

## 🔄 Step 7: API Testing with curl/Postman

### Test All Endpoints

**1. Authentication:**
```bash
curl -X POST http://127.0.0.1:8000/api/auth/token/ \
  -H "Content-Type: application/json" \
  -d '{"email":"your-email@test.com","password":"your-password"}'
```

**2. Get Current User:**
```bash
curl http://127.0.0.1:8000/api/accounts/me/ \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

**3. Expert Dashboard:**
```bash
curl http://127.0.0.1:8000/api/profiles/expert/dashboard/ \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

**4. Network Search:**
```bash
curl "http://127.0.0.1:8000/api/network/search/?q=developer&role=EXPERT" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

**5. Opportunities Feed:**
```bash
curl http://127.0.0.1:8000/api/opportunities/feed/ \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

---

## 🛠️ Step 8: Advanced Testing

### Test with Multiple Users

Create test users:
```bash
python manage.py shell
```

```python
from accounts.models import CustomUser

# Create Expert
expert = CustomUser.objects.create_user(
    email='expert@test.com',
    password='testpass123',
    full_name='Test Expert',
    role='EXPERT'
)

# Create Visionary
visionary = CustomUser.objects.create_user(
    email='visionary@test.com',
    password='testpass123',
    full_name='Test Visionary',
    role='VISIONARY'
)

# Create Founder
founder = CustomUser.objects.create_user(
    email='founder@test.com',
    password='testpass123',
    full_name='Test Founder',
    role='FOUNDER'
)

print("Test users created!")
```

Then login with each to test role-specific dashboards.

---

## 🚀 Production Deployment (After Testing)

Once local testing passes:

### 1. Update CORS for Production

Edit `config/settings.py`:
```python
CORS_ALLOW_ALL_ORIGINS = False
CORS_ALLOWED_ORIGINS = [
    "https://your-frontend-domain.com",
    "https://www.your-frontend-domain.com",
]
```

### 2. Update Frontend API URL

Edit `frontend/.env.local`:
```env
NEXT_PUBLIC_API_URL=https://your-django-domain.com/api
```

### 3. Deploy

**Vercel:**
```bash
cd frontend
vercel --prod
```

**Or cPanel:**
```bash
bash deploy.sh
```

---

## ✅ Success Checklist

Before going live, verify:

- [ ] Django API returns JSON correctly
- [ ] Next.js builds without errors
- [ ] Login flow works end-to-end
- [ ] All role dashboards accessible
- [ ] Network search returns results
- [ ] Opportunities page loads jobs
- [ ] Mobile navigation works
- [ ] No console errors
- [ ] Lighthouse scores are good
- [ ] All API endpoints tested with curl

---

## 🆘 Getting Help

If you encounter issues:

1. **Check logs:**
   - Django: Terminal where `runserver` is running
   - Next.js: Browser console (F12)

2. **Verify setup:**
   - Django running on port 8000?
   - Next.js running on port 3000?
   - `.env.local` has correct API URL?
   - CORS enabled in Django?

3. **Restart everything:**
   - Stop Django (Ctrl+C)
   - Stop Next.js (Ctrl+C)
   - Start Django: `python manage.py runserver`
   - Start Next.js: `npm run dev`

---

**Happy Testing! 🎉**
