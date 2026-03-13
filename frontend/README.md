# Core_Link Next.js Frontend - Complete Production-Ready Platform

## Overview

This is the complete Next.js frontend for Core_Link, built to match the Django templates exactly while providing superior performance and user experience.

## Project Structure

```
frontend/
├── src/
│   ├── app/
│   │   ├── dashboard/         # Main dashboard (redirects to role-specific)
│   │   ├── expert/           # Expert workspace
│   │   ├── visionary/        # Visionary workspace
│   │   ├── founder/          # Founder workspace
│   │   ├── network/          # Network/Pool page
│   │   ├── opportunities/    # Jobs & opportunities
│   │   ├── login/            # Authentication
│   │   ├── layout.tsx        # Root layout
│   │   └── globals.css       # Global styles
│   ├── components/
│   │   ├── Navigation.tsx    # Floating nav + mobile bottom nav
│   │   └── ProtectedLayout.tsx # Auth wrapper
│   ├── lib/
│   │   └── api.ts            # Complete API client
│   ├── stores/
│   │   └── authStore.ts      # Zustand auth store
│   └── types/
│       └── index.ts          # TypeScript types
├── package.json
├── tsconfig.json
├── tailwind.config.js
├── next.config.js
└── vercel.json
```

## Design System

The frontend exactly matches the Django template design:

### Colors
- **Brand Blue**: #0A66C2 (LinkedIn-style blue)
- **Slate Grays**: #0F172A to #F8FAFC
- **Status Colors**: Emerald (active), Amber (pending), Red (rejected)

### Typography
- **Headings**: Plus Jakarta Sans
- **Body**: Inter

### Components
- **Structural Cards**: White cards with subtle shadows
- **Soft Blue Buttons**: Primary action buttons
- **Ghost Buttons**: Icon buttons for actions
- **Status Badges**: Rounded badges for status indicators

## Deployment

### Option 1: Vercel (Recommended)

1. Push code to GitHub
2. Connect to Vercel
3. Set environment variables:
   - `NEXT_PUBLIC_API_URL`: Your Django backend URL
4. Deploy

### Option 2: cPanel Shared Hosting

1. Run the deployment script:
   ```bash
   bash deploy.sh
   ```
2. Upload the generated archive to cPanel
3. Extract and configure Node.js app
4. Set environment variables in cPanel

## Environment Variables

Create `.env.local`:
```
NEXT_PUBLIC_API_URL=http://localhost:8000/api
```

For production:
```
NEXT_PUBLIC_API_URL=https://your-django-domain.com/api
```

## Backend Integration

The frontend connects to Django REST API endpoints:

- **Auth**: `/api/auth/token/`, `/api/auth/token/refresh/`
- **User**: `/api/accounts/me/`
- **Expert**: `/api/profiles/expert/*`
- **Visionary**: `/api/profiles/visionary/*`
- **Founder**: `/api/profiles/founder/*`
- **Network**: `/api/network/*`
- **Opportunities**: `/api/opportunities/*`

## Migration Strategy

1. **Phase 1**: Deploy frontend to subdomain (app.yourdomain.com)
2. **Phase 2**: Test thoroughly with beta users
3. **Phase 3**: Gradual traffic shift (10%, 50%, 100%)
4. **Phase 4**: Remove Django templates

Both frontends can coexist - zero downtime, zero data loss.

## Features

- ⚡ Next.js 14 with App Router
- 🔐 JWT Authentication with auto-refresh
- 📱 Mobile-first responsive design
- 🎨 Exact match to Django templates
- 🚀 Superior performance (faster than Django templates)
- 💾 Zustand state management
- 🔄 Real-time data with React Query
- 🎯 TypeScript for type safety

## API Layer Created

Complete Django REST API with:
- JWT Authentication (djangorestframework-simplejwt)
- CORS support for frontend
- Throttling & rate limiting
- Serializers for all models
- Views for all CRUD operations
- URL routing for all endpoints

## Next Steps

1. Install dependencies: `cd frontend && npm install`
2. Configure environment variables
3. Test locally: `npm run dev`
4. Deploy to Vercel or cPanel
5. Gradually migrate traffic from Django templates

---

**Built for Core_Link** - Production-ready Next.js frontend that users won't even notice was upgraded. They'll just experience blazing fast speed!
