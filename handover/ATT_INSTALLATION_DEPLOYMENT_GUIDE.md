# ATT 2.0: TECHNICAL INSTALLATION & DEPLOYMENT GUIDE
**Project:** Automatic Timetable Generator 2.0 (ATT 2.0)  
**Institution:** Amrita Vishwa Vidyapeetham, Mysuru Campus  
**Target Environment:** Windows Server / Windows Workstation (Local, Staging, Production)  
**File Location:** `D:\ATT\handover\ATT_INSTALLATION_DEPLOYMENT_GUIDE.md`  
**Revision:** 2.0.0 (Production Handover Edition)  
**Date:** November 2026  

---

## 1. Prerequisites & System Requirements

### 1.1 Hardware Specifications
- **CPU:** Minimum 4 Cores (Intel Xeon / Core i5 or AMD equivalent; 8 cores recommended for high-concurrency optimization).
- **RAM:** Minimum 8 GB (16 GB recommended for concurrent Next.js server and Python engine).
- **Storage:** 20 GB available SSD storage (for operating system, Node packages, Python virtual environments, and daily backups).
- **Network:** 1 Gbps Ethernet adapter; inbound port 80/443 for web traffic.

### 1.2 Software Dependencies
- **Operating System:** Microsoft Windows Server 2022 / Windows 11 Pro (64-bit).
- **Python Runtime:** Python 3.12.x (ensure `Add Python to PATH` is selected during setup).
- **Node.js Runtime:** Node.js v20.x or v22.x LTS (includes npm).
- **Web Reverse Proxy:** Caddy v2.x (recommended for automatic zero-configuration TLS) or Nginx for Windows.
- **Git Version Control:** Git for Windows (v2.40+).

---

## 2. Environment Architecture & Domain Mapping

ATT 2.0 uses a dual-origin decoupled architecture:

| Environment | Frontend URL | Backend API URL | Supabase Data Source |
| :--- | :--- | :--- | :--- |
| **Local Development** | `http://localhost:3000` | `http://localhost:8000/api/v1` | Local SQLite / Supabase REST |
| **Campus Staging** | `https://staging-att.amrita.edu` | `https://staging-att-api.amrita.edu/api/v1` | Staging Supabase Project |
| **Production Launch**| `https://att.amrita.edu` | `https://att-api.amrita.edu/api/v1` | Production Supabase Project (RLS Enforced) |

---

## 3. Step-by-Step Installation & Configuration

### Step 3.1: Clone or Copy Project Repository
Open an administrative PowerShell prompt:
```powershell
# Navigate to deployment root
cd D:\

# Clone from institutional repository or navigate to workspace
cd D:\ATT
```

### Step 3.2: Python Backend Environment Setup
```powershell
# Verify Python version (must be 3.12+)
python --version

# Create virtual environment in backend directory
cd D:\ATT\backend
python -m venv venv

# Activate virtual environment
.\venv\Scripts\Activate.ps1

# Upgrade pip
python -m pip install --upgrade pip

# Install required dependencies
pip install fastapi uvicorn[standard] pydantic pydantic-settings python-jose[cryptography] passlib[bcrypt] asyncpg sqlalchemy httpx python-multipart
```

### Step 3.3: Backend Environment Configuration (`backend/.env`)
Create `D:\ATT\backend\.env` (or copy from template). Use strict placeholders for all sensitive credentials:

```ini
# ─── ATT 2.0 Backend Configuration ──────────────────────────────
APP_NAME="ATT System"
APP_VERSION="2.0.0"
ENVIRONMENT="production"
DEBUG=False
ALLOW_OFFLINE_FALLBACK=False

# ─── Supabase Cloud Database (Use Placeholders) ─────────────────
SUPABASE_URL="https://[YOUR_SUPABASE_PROJECT_REF].supabase.co"
SUPABASE_ANON_KEY="[YOUR_SUPABASE_ANON_KEY]"
SUPABASE_SERVICE_ROLE_KEY="[YOUR_SUPABASE_SERVICE_ROLE_KEY]"

# ─── Direct PostgreSQL Connection Strings ───────────────────────
DATABASE_URL="postgresql+asyncpg://postgres.[YOUR_PROJECT_REF]:[YOUR_DB_PASSWORD]@aws-0-ap-south-1.pooler.supabase.com:6543/postgres"
SYNC_DATABASE_URL="postgresql://postgres.[YOUR_PROJECT_REF]:[YOUR_DB_PASSWORD]@aws-0-ap-south-1.pooler.supabase.com:6543/postgres"

# ─── Cryptographic Application Secret ───────────────────────────
SECRET_KEY="[GENERATE_A_64_CHAR_HEX_SECRET_VIA_PYTHON_SECRETS]"
ALGORITHM="HS256"
ACCESS_TOKEN_EXPIRE_MINUTES=1440

# ─── CORS Whitelist ─────────────────────────────────────────────
ALLOWED_ORIGINS="https://att.amrita.edu,http://localhost:3000"
```

### Step 3.4: Frontend Setup & Build
Open a second PowerShell terminal:
```powershell
cd D:\ATT\frontend

# Verify Node.js
node --version
npm --version

# Install frontend dependencies
npm install

# Configure Frontend Environment Variables (frontend/.env.local)
```

Create `D:\ATT\frontend\.env.local`:
```ini
# ─── Frontend Environment Configuration ─────────────────────────
NEXT_PUBLIC_SUPABASE_URL="https://[YOUR_SUPABASE_PROJECT_REF].supabase.co"
NEXT_PUBLIC_SUPABASE_ANON_KEY="[YOUR_SUPABASE_ANON_KEY]"

# Backend API Endpoint
NEXT_PUBLIC_API_URL="https://att-api.amrita.edu/api/v1"
```

Compile the optimized production Next.js build:
```powershell
npm run build
```
*(Verification: Build must finish with 0 errors and output 33 static pages).*

---

## 4. Database Initialization & Schema Migration

Before running the application in production:
1. Ensure the PostgreSQL database on Supabase has been created.
2. In the Supabase SQL Editor, execute the core schema file:
   [scripts/supabase_migration.sql](file:///D:/ATT/scripts/supabase_migration.sql).
3. Execute the Row Level Security policy script:
   [ATT_POSTGRESQL_RLS_AUDIT.md](file:///D:/ATT/ATT_POSTGRESQL_RLS_AUDIT.md) (Section 5).
4. Import campus baseline reference data:
   [scripts/supabase_import_all_data.sql](file:///D:/ATT/scripts/supabase_import_all_data.sql).

---

## 5. Process Management & Production Startup

To maintain continuous 24/7 uptime on Windows Server, configure backend and frontend services using NSSM (Non-Sucking Service Manager) or PM2 for Windows.

### 5.1 Manual Startup for Testing
```powershell
# Terminal 1: Start Backend (FastAPI on Port 8000)
cd D:\ATT\backend
.\venv\Scripts\Activate.ps1
uvicorn app.main:app --host 127.0.0.1 --port 8000 --workers 4

# Terminal 2: Start Frontend (Next.js on Port 3000)
cd D:\ATT\frontend
npm run start -- --port 3000
```

### 5.2 Windows Service Registration via NSSM
Download NSSM and execute in an administrative prompt:
```powershell
# 1. Install Backend Service
nssm install ATT_Backend "D:\ATT\backend\venv\Scripts\python.exe" "-m uvicorn app.main:app --host 127.0.0.1 --port 8000 --workers 4"
nssm set ATT_Backend AppDirectory "D:\ATT\backend"
nssm set ATT_Backend Start SERVICE_AUTO_START
nssm start ATT_Backend

# 2. Install Frontend Service
nssm install ATT_Frontend "C:\Program Files\nodejs\npm.cmd" "run start -- --port 3000"
nssm set ATT_Frontend AppDirectory "D:\ATT\frontend"
nssm set ATT_Frontend Start SERVICE_AUTO_START
nssm start ATT_Frontend
```

---

## 6. Reverse Proxy & SSL Configuration (Caddy Server)

Download Caddy for Windows (`caddy.exe`) and place it in `C:\Caddy\caddy.exe`. Create `C:\Caddy\Caddyfile`:

```caddy
# ================================================================
# Caddyfile: ATT 2.0 Production Domain Configuration
# ================================================================

# Frontend: Main Campus Timetable Portal
att.amrita.edu {
    # Automatic Let's Encrypt TLS / Institutional SSL Certificate
    tls /path/to/amrita_ssl.crt /path/to/amrita_ssl.key

    # Proxy all web requests to Next.js
    reverse_proxy 127.0.0.1:3000

    # Compression
    encode gzip zstd

    # Security Headers
    header {
        Strict-Transport-Security "max-age=31536000; includeSubDomains"
        X-Content-Type-Options "nosniff"
        X-Frame-Options "DENY"
        Referrer-Policy "strict-origin-when-cross-origin"
    }
}

# Backend: REST API Services
att-api.amrita.edu {
    tls /path/to/amrita_ssl.crt /path/to/amrita_ssl.key

    # Route /api/v1 to FastAPI
    reverse_proxy 127.0.0.1:8000 {
        header_up Host {host}
        header_up X-Real-IP {remote}
        header_up X-Forwarded-For {remote}
        header_up X-Forwarded-Proto {scheme}
    }

    encode gzip zstd
}
```

Run Caddy as a service:
```powershell
caddy run --config C:\Caddy\Caddyfile
```

---

## 7. Verification, Health Probes & Monitoring

### 7.1 Verify Liveness Probe
```powershell
curl.exe -i http://127.0.0.1:8000/health
```
**Expected Response:** `HTTP/1.1 200 OK`  
`{"status":"healthy","app":"ATT System","version":"2.0.0","environment":"production"}`

### 7.2 Verify Readiness & Database Probe
```powershell
curl.exe -i http://127.0.0.1:8000/ready
```
**Expected Response:** `HTTP/1.1 200 OK`  
`{"status":"ready","database":"connected","engine":"available","version":"2.0.0"}`

### 7.3 Log Inspection
FastAPI logs all incoming requests in real-time with duration and status code via `ProductionLoggingMiddleware`. Inspect logs at `D:\ATT\backend\logs\` or via standard service output.
