# Core_Link Django → Next.js Migration Guide

## Overview
Transform your Django monolith into a modern decoupled architecture:
- **Backend**: Django REST API (preserves all user data)
- **Frontend**: Next.js 14 with TypeScript, TailwindCSS, React Query

## Phase 1: Backend API Development (Weeks 1-2)

### Step 1: Install Dependencies
```bash
pip install djangorestframework djangorestframework-simplejwt django-cors-headers
```

### Step 2: Update settings.py
Add to your `config/settings.py`:
```python
INSTALLED_APPS += [
    'rest_framework',
    'corsheaders',
    'rest_framework_simplejwt.token_blacklist',
]

MIDDLEWARE.insert(0, 'corsheaders.middleware.CorsMiddleware')

# Import REST settings
from .rest_settings import *
```

### Step 3: Create API Serializers
Create `*/api/serializers.py` for each app:
- accounts (Users, Social Links, Contact Methods)
- profiles (ExpertProfile, VisionaryProfile, FounderProfile, Company)
- workspace (Teams, Chat)
- network (Search, Posts)
- opportunities (Jobs, Applications)

### Step 4: Create API Views
Create `*/api/views.py` with:
- ModelViewSets for CRUD operations
- Custom views for complex queries
- Search endpoints

### Step 5: Wire Up URLs
Update `config/urls.py`:
```python
path('api/', include('config.api_urls')),
```

## Phase 2: Frontend Setup (Week 3)

### Initialize Next.js Project
```bash
cd frontend
npm install
npm run dev
```

### Project Structure
```
frontend/
├── src/
│   ├── app/                    # Next.js App Router
│   │   ├── (dashboard)/        # Private routes
│   │   │   ├── expert/
│   │   │   ├── visionary/
│   │   │   └── founder/
│   │   ├── api/                # API routes (proxy)
│   │   ├── login/
│   │   ├── register/
│   │   └── page.tsx            # Landing page
│   ├── components/
│   │   ├── ui/                 # shadcn/ui components
│   │   ├── forms/              # Form components
│   │   └── layout/             # Layout components
│   ├── hooks/                  # Custom React hooks
│   ├── lib/
│   │   ├── api.ts              # Axios instance
│   │   └── utils.ts            # Utilities
│   ├── stores/                 # Zustand stores
│   └── types/                  # TypeScript types
├── public/
└── next.config.js
```

## Phase 3: Zero-Downtime Migration Strategy

### Strategy: Subdomain + Cookie-Based Routing

**Week 4-5: Parallel Development**
- Keep Django templates running at `corelink.com`
- Deploy Next.js to `app.corelink.com`
- Both share the same database
- Both use the same authentication (JWT)

**Week 6: Gradual Rollout**
1. **Day 1**: Beta users only
   - Add feature flag in User model: `use_new_frontend`
   - Middleware redirects flagged users to `app.corelink.com`
   
2. **Day 3**: 10% of traffic
   - Random rollout to non-paying users
   - Monitor error rates and performance
   
3. **Day 7**: 50% of traffic
   - Include all user types
   - Monitor closely
   
4. **Day 14**: 100% traffic
   - Complete cutover
   - Django templates still accessible as fallback

**Week 8: Sunset Django Templates**
- Remove template views
- Keep only API endpoints
- Archive old frontend code

## Phase 4: Data Preservation

### Critical: User Sessions
During transition, implement dual authentication:
```python
# Django middleware
def dual_auth_middleware(get_response):
    def middleware(request):
        # Check for JWT token in header
        auth_header = request.META.get('HTTP_AUTHORIZATION', '')
        if auth_header.startswith('Bearer '):
            # JWT auth
            pass
        else:
            # Session auth (old Django)
            pass
        return get_response(request)
    return middleware
```

### Database Strategy
- **NO migrations needed** - keep same schema
- Both frontends read/write to same tables
- Add `frontend_version` tracking column (optional)

## Phase 5: Key Implementation Details

### Authentication Bridge
```typescript
// frontend/src/lib/auth.ts
export const login = async (email: string, password: string) => {
  const response = await apiClient.post('/auth/token/', { email, password });
  const { access, refresh } = response.data;
  
  localStorage.setItem('access_token', access);
  localStorage.setItem('refresh_token', refresh);
  
  // Also set cookie for SSR
  document.cookie = `access_token=${access}; path=/; secure; samesite=strict`;
};
```

### Role-Based Routing
```typescript
// frontend/src/middleware.ts
import { NextResponse } from 'next/server';
import type { NextRequest } from 'next/server';

export function middleware(request: NextRequest) {
  const token = request.cookies.get('access_token');
  const userRole = request.cookies.get('user_role');
  
  if (!token) {
    return NextResponse.redirect(new URL('/login', request.url));
  }
  
  // Route based on role
  const path = request.nextUrl.pathname;
  if (path.startsWith('/expert') && userRole?.value !== 'EXPERT') {
    return NextResponse.redirect(new URL('/dashboard', request.url));
  }
  
  return NextResponse.next();
}
```

### API Client with Auto-Refresh
See `src/lib/api.ts` for implementation.

## Migration Timeline

| Week | Task | Risk Level |
|------|------|------------|
| 1 | Install DRF, create serializers | Low |
| 2 | Build API views, test endpoints | Low |
| 3 | Set up Next.js project | Low |
| 4 | Build core pages (login, dashboard) | Medium |
| 5 | Build role-specific features | Medium |
| 6 | Beta rollout (internal users) | Medium |
| 7 | Gradual traffic migration | High |
| 8 | 100% cutover | High |
| 9 | Remove Django templates | Low |

## Rollback Plan

If issues occur during migration:

1. **Immediate**: Revert DNS/routing to Django templates
2. **Short-term**: Fix bugs in Next.js, redeploy
3. **Long-term**: Both frontends can coexist indefinitely

## Performance Targets

- Page Load: < 2 seconds (currently likely 4-5s with Django templates)
- Time to Interactive: < 3 seconds
- API Response: < 200ms (p95)
- Bundle Size: < 200KB initial

## Cost Implications

**Current**: Single Django server
**New**: 
- Django API server (same size)
- Next.js server (Vercel: $0-20/month)
- CDN (Vercel included)

**Total added cost**: ~$20-50/month for better performance

## Testing Checklist

- [ ] User authentication (JWT flow)
- [ ] Role-based access control
- [ ] Profile CRUD operations
- [ ] Company management (Founders)
- [ ] Team collaboration (Visionaries)
- [ ] Expert search and profiles
- [ ] Job posting and applications
- [ ] Real-time chat (if applicable)
- [ ] File uploads (avatars, media)
- [ ] Mobile responsiveness
- [ ] SEO meta tags
- [ ] Error handling and 404s

## Support Strategy

During migration:
1. Monitor error logs hourly
2. Slack/Discord channel for user feedback
3. "Switch to old version" button for frustrated users
4. Daily check-ins with engineering team

## Success Metrics

- Zero data loss
- < 5 minute downtime total
- User complaint rate < 2%
- Page load time improved by 50%+
- SEO rankings maintained
