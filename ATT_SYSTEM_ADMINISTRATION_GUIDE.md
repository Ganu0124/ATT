# ATT 2.0: SYSTEM ADMINISTRATION & OPERATIONS GUIDE
## Infrastructure Maintenance, Docker Management, Backup Automation, and Security Operations
### Institution: Amrita Vishwa Vidyapeetham, Mysuru Campus
**Workspace:** `D:\ATT`  
**Target Audience:** Campus DevOps Engineers, Database Administrators, System Administrators  
**Date:** November 29, 2026

---

## 1. System Overview

ATT 2.0 is an enterprise multi-tier scheduling platform. The stack consists of:
- **Frontend:** Next.js 16.3.0 standalone Node.js server (Port 3000).
- **Backend:** FastAPI Python 3.11/3.12 ASGI application running on Uvicorn (Port 8000).
- **Database:** PostgreSQL 15+ hosted on Supabase Cloud with 21 relational tables and 26 RLS policies.
- **Engine:** Python-based Constraint Satisfaction Problem (CSP) with Dynamic LCV, Adaptive Genetic Algorithm (GA), and 2-opt Local Search.

---

## 2. Server Startup & Service Management

### Option A: Local Process Management (Windows / Linux)
```bash
# 1. Start FastAPI Backend
cd D:\ATT\backend
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 4

# 2. Start Next.js Frontend (Production Mode)
cd D:\ATT\frontend
npm run build
npm run start -- -p 3000
```

### Option B: Docker Compose Container Management
```bash
# Start all services in background
docker compose up -d

# Check running container statuses
docker compose ps

# Tail aggregated logs
docker compose logs -f --tail=100

# Restart backend after configuration update
docker compose restart backend

# Graceful shutdown
docker compose down
```

---

## 3. Database Maintenance & Routine Operations

### Automated Nightly Database Dump
Add to Linux crontab (`crontab -e`):
```bash
# Nightly backup at 02:00 AM IST
0 2 * * * /bin/bash /opt/att/scripts/backup_db.sh >> /var/log/att_backup.log 2>&1
```

### Database Health & Integrity Verification
Execute the integrity audit script to verify all 21 tables, foreign keys, and RLS policies:
```bash
python scripts/verify_database_integrity.py
```

### Re-Indexing PostgreSQL Tables
Run every 6 months to maintain high-speed query execution:
```sql
REINDEX TABLE public.timetable_entries;
REINDEX TABLE public.rooms;
REINDEX TABLE public.subject_assignments;
REINDEX TABLE public.faculty_details;
```

---

## 4. Security & Access Operations

### Auditing Privileged Access
Super Admin accounts must be granted sparingly. To inspect all registered administrators:
```sql
SELECT id, email, role, created_at 
FROM public.profiles 
WHERE role IN ('super_admin', 'admin');
```

### Rotating Service Role Credentials
1. In the Supabase Dashboard, generate a new `service_role` key under **Settings $\rightarrow$ API**.
2. Update `backend/.env` with the new key.
3. Restart backend workers:
   ```bash
   docker compose restart backend
   ```
4. Verify system readiness via `curl http://localhost:8000/ready`.

---

## 5. System Health Monitoring Probes

Configure your monitoring agent (Nagios, Prometheus, Datadog, or Uptime Kuma) to probe:

1. **Liveness Probe:**
   - URL: `http://localhost:8000/health`
   - Expected Response: HTTP 200 OK
   - Frequency: Every 15 seconds.
2. **Readiness Probe:**
   - URL: `http://localhost:8000/ready`
   - Expected Response: `{"status": "ready", "database": "connected", ...}`
   - Frequency: Every 60 seconds.
3. **Frontend Dashboard Probe:**
   - URL: `http://localhost:3000/login`
   - Expected Response: HTTP 200 OK.
