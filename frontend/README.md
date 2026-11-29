# ATT System — AI-Powered Automatic Timetable Management

A full-stack timetable management system with Supabase authentication, PostgreSQL database, and admin dashboard.

## Tech Stack

| Layer | Technology |
|:---|:---|
| Frontend | Next.js 15, TypeScript, App Router |
| Styling | Vanilla CSS (glass-morphism design system) |
| Auth & DB | Supabase (PostgreSQL + Auth) |
| Backend | FastAPI (Python) |
| State | Zustand |

---

## 1. Supabase Project Setup

1. Go to [https://supabase.com](https://supabase.com) and create a new project
2. Note your **Project URL** and **Anon/Publishable Key** from: **Settings → API**

---

## 2. Environment Variables

Copy `.env.example` to `.env.local`:

```bash
cp .env.example .env.local
```

Fill in your values:

```env
NEXT_PUBLIC_SUPABASE_URL=https://your-project.supabase.co
NEXT_PUBLIC_SUPABASE_ANON_KEY=your-anon-key
NEXT_PUBLIC_API_URL=http://localhost:8000/api/v1
```

> ⚠️ **Never** commit `.env.local` or expose your service-role key in the frontend.

---

## 3. Database Migration

Run the SQL migration in the **Supabase SQL Editor** (Project → SQL Editor → New Query):

```
scripts/supabase_auth_migration.sql
```

This creates:
- `public.profiles` table (with snake_case columns)
- `public.admin_activity` table
- `handle_new_user()` trigger (auto-creates profile on registration)
- `set_updated_at()` trigger
- `is_admin()` security helper function
- All RLS policies
- Indexes

---

## 4. Authentication Setup

Authentication uses **Supabase Email/Password** auth. No additional configuration needed — it's enabled by default.

To enable email confirmation:
- Supabase Dashboard → Authentication → Email → Enable "Confirm email"

---

## 5. Row Level Security (RLS)

RLS is enabled on all tables. The policies enforce:

| Table | Policy | Rule |
|:---|:---|:---|
| `profiles` | Own read | Users can only read their own profile |
| `profiles` | Admin read all | Admins can read all profiles |
| `profiles` | Own update safe | Users can update their own profile, but **cannot change role or account_status** |
| `profiles` | Admin update all | Admins can update any profile |
| `admin_activity` | Admin read | Only admins can read activity logs |
| `admin_activity` | Admin insert | Only admins can write activity logs |

The `is_admin()` function uses `SECURITY DEFINER` and checks both role and account_status.

---

## 6. Local Development

```bash
# Install dependencies
cd frontend
npm install

# Start dev server
npm run dev
```

Frontend runs at [http://localhost:3000](http://localhost:3000)

For the FastAPI backend:
```bash
cd backend
.venv\Scripts\python.exe -m uvicorn app.main:app --reload --port 8000
```

---

## 7. Creating the First Admin Account

After running the migration, promote any user to admin via SQL:

```sql
-- In the Supabase SQL Editor:
UPDATE public.profiles
SET role = 'admin'
WHERE email = 'your-email@example.com';
```

> **Security note**: Never allow users to self-register as admin. The register page always creates `role = 'user'`. Admin role can only be assigned via SQL or by an existing admin through the admin dashboard.

---

## 8. Production Deployment

### Firebase / Cloud Run / Vercel

Set environment variables in your hosting platform:

```
NEXT_PUBLIC_SUPABASE_URL=https://your-project.supabase.co
NEXT_PUBLIC_SUPABASE_ANON_KEY=your-anon-key
NEXT_PUBLIC_API_URL=https://your-api.run.app/api/v1
```

Build:
```bash
npm run build
```

### Docker

```bash
docker build -t att-frontend .
docker run -p 3000:3000 \
  -e NEXT_PUBLIC_SUPABASE_URL=... \
  -e NEXT_PUBLIC_SUPABASE_ANON_KEY=... \
  att-frontend
```

---

## 9. Admin Dashboard Features

| Feature | Location |
|:---|:---|
| Admin profile card | `/dashboard/admin` |
| System statistics (live from Supabase) | `/dashboard/admin` |
| User management table | `/dashboard/admin` |
| Role management | Admin dashboard |
| Activate/Deactivate users | Admin dashboard |
| Admin activity log | Admin dashboard |
| Department management | `/dashboard/admin/departments` |
| Faculty management | `/dashboard/admin/faculty` |
| Room management | `/dashboard/admin/rooms` |
| Subject management | `/dashboard/admin/subjects` |
| Section management | `/dashboard/admin/sections` |
| Assignment management | `/dashboard/admin/assignments` |

---

## 10. Troubleshooting

### "Invalid email or password"
- Check Supabase Auth → Users — is the account confirmed?
- If using email confirmation: check inbox for confirmation email

### Dashboard shows old demo data
- The migration may not have run. Run `scripts/supabase_auth_migration.sql` in Supabase SQL Editor
- Check browser console for column mismatch errors

### Admin dashboard access denied
- Verify `role = 'admin'` in the `profiles` table
- Verify `account_status = 'active'`
- The middleware checks role server-side — cannot be bypassed

### RLS errors in browser console
- Ensure `is_admin()` function was created (run migration)
- Check that `GRANT SELECT, INSERT, UPDATE ON public.profiles TO authenticated` was run

### "Missing Supabase environment variables"
- Create `frontend/.env.local` from `.env.example`
- Restart the dev server after creating the file
