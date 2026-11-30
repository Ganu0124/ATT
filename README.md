gabuujdxkadddsdas# 🎓 ATT 2.0: Intelligent Automatic Timetable Generator
## Amrita Vishwa Vidyapeetham, Mysuru Campus

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](./LICENSE)
[![Next.js](https://img.shields.io/badge/Next.js-16.3-black)](https://nextjs.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115-009688)](https://fastapi.tiangolo.com)
[![Supabase](https://img.shields.io/badge/Supabase-PostgreSQL-3ECF8E)](https://supabase.io)
[![Tests](https://img.shields.io/badge/Tests-60%2F60%20Passing-brightgreen)](#)
[![Staging Workflow](https://img.shields.io/badge/Staging%20Workflow-28%2F28%20Passing-brightgreen)](#)
[![Phase 7](https://img.shields.io/badge/Phase%207-Completed%20%26%20Handover%20Ready-blue)](#)
[![Final Audit](https://img.shields.io/badge/Independent%20Audit-Verified%20(3--Pillar%20Decision)-brightgreen)](./ATT_FINAL_INDEPENDENT_AUDIT.md)
[![Release Candidate](https://img.shields.io/badge/Release%20Branch-release%2Fatt--2.0-blue)](./final_execution/RELEASE_VERIFICATION.md)
[![Automated Tests](https://img.shields.io/badge/Automated%20Tests-117%2F117%20Passed-brightgreen)](./final_execution/FINAL_TEST_RESULTS.md)
[![CSE Pilot](https://img.shields.io/badge/CSE%20Pilot-Ready%20for%20Launch-brightgreen)](./final_execution/CSE_PILOT_DEPLOYMENT_GUIDE.md)
[![Public Production](https://img.shields.io/badge/Public%20Production-NO--GO%20(Gated)-red)](./final_execution/FINAL_RELEASE_DECISION.md)

A production-ready, AI-powered automatic college timetable management system with conflict-free scheduling using Constraint Satisfaction Problems (CSP) with Dynamic LCV, Genetic Algorithms with Adaptive Mutation, and 2-opt Local Search for Amrita Vishwa Vidyapeetham, Mysuru Campus. All development phases and final pilot execution preparations are complete on branch `release/att-2.0`.

---

## 🚀 Final Action Execution & CSE Pilot Readiness Status

The system completed final operational preparation and independent verification on November 29, 2026. Complete operational guides, test matrices, optimization benchmarks, and UAT workbooks are archived in [final_execution/](./final_execution/FINAL_EXECUTION_SUMMARY.md).

```
╔══════════════════════════════════════════════════════════════════════════════════════════════╗
║                                  SIX INDEPENDENT RELEASE DECISIONS                            ║
╠═════════════════════════════════════════╦══════════════════════╦═════════════════════════════╣
║ Deployment Scope                        ║ Readiness Verdict    ║ Justification & Conditions  ║
╠═════════════════════════════════════════╬══════════════════════╬═════════════════════════════╣
║ 1. Local Application Readiness          ║ GO                   ║ 100% automated tests pass.  ║
║                                         ║                      ║ 0 hard constraint violations║
╠═════════════════════════════════════════╬══════════════════════╬═════════════════════════════╣
║ 2. Technical Staging Readiness          ║ GO                   ║ Local server & API verified.║
║                                         ║                      ║ Bit-perfect DR restore drills║
╠═════════════════════════════════════════╬══════════════════════╬═════════════════════════════╣
║ 3. External Staging Readiness           ║ CONDITIONAL GO       ║ Permitted on Campus Intranet║
║                                         ║ (Campus Intranet)    ║ (Blocked from Public Cloud) ║
╠═════════════════════════════════════════╬══════════════════════╬═════════════════════════════╣
║ 4. Public Production Readiness          ║ NO-GO                ║ Blocked by external DNS and ║
║                                         ║ (Strictly Prohibited)║ Supabase credential rotation║
╠═════════════════════════════════════════╬══════════════════════╬═════════════════════════════╣
║ 5. Supervised CSE Pilot Readiness       ║ GO                   ║ Full CSE dataset verified.  ║
║                                         ║ (Campus Controlled)  ║ Runbooks & UAT prepared.    ║
╠═════════════════════════════════════════╬══════════════════════╬═════════════════════════════╣
║ 6. Full Institutional Rollout Readiness ║ PENDING APPROVAL     ║ Awaiting physical Human UAT ║
║                                         ║ (Post-Pilot)         ║ & Dean formal sign-offs.    ║
╚═════════════════════════════════════════╩══════════════════════╩═════════════════════════════╝
```

### Operational Documentation Catalog (`final_execution/`)
- [CSE Pilot Deployment Guide](./final_execution/CSE_PILOT_DEPLOYMENT_GUIDE.md) — Pilot operations, quick-starts, and escalation directory.
- [CSE Pilot Human UAT Workbook](./final_execution/CSE_PILOT_HUMAN_UAT.xlsx) — 20 structured test scenarios across 5 campus roles.
- [Academic Timetable Final Validation](./final_execution/ACADEMIC_TIMETABLE_FINAL_VALIDATION.md) — H1–H20 constraint audit and curriculum verification.
- [Optimization Benchmark Report](./final_execution/OPTIMIZATION_FINAL_REPORT.md) — 4-engine comparison with [Optimization Results](./final_execution/OPTIMIZATION_FINAL_RESULTS.xlsx).
- [Consolidated Test Results](./final_execution/FINAL_TEST_RESULTS.md) — 117+ automated test runs with 100% pass rate.
- [Final Remaining Tasks & Blockers](./final_execution/FINAL_REMAINING_TASKS.xlsx) — Categorized register of remaining administrative tasks.
- [Final Release Decision](./final_execution/FINAL_RELEASE_DECISION.md) — Exhaustive justification of the 6 independent release decisions.
- [Executive Execution Summary](./final_execution/FINAL_EXECUTION_SUMMARY.md) — High-level summary of all completed work.

---

## ⚖️ Final Independent Deployment Audit Status

The project underwent an independent post-implementation technical verification on November 29, 2026.

```
+───────────────────────────────────────────────────────────────────────────────────+
|                        FINAL INDEPENDENT AUDIT VERDICTS                           |
+───────────────────────────────────────────────────────────────────────────────────+
| Decision A: Technical Readiness           │  GO (APPROVED - Enterprise Quality)   |
| Decision B: Production Deployment         │  CONDITIONAL GO (4 Blockers to Clear) |
| Decision C: Institutional Campus Rollout  │  HOLD (Approved for CSE Pilot Only)   |
+───────────────────────────────────────────────────────────────────────────────────+
```

### Key Technical Verification Findings
1. **Algorithmic Engine & Determinism:** 100% bit-for-bit identical outputs across runs (seed=42), 71/71 placed sessions, 0 hard violations on H1–H20, and 75.47% fitness score.
2. **Dynamic Conflict Repair:** 100% success across 7 failure scenarios in 2.04s average; locked session coordinates remain 100% pinned.
3. **Frontend Application:** Next.js 15+ App Router compiles cleanly (`npx tsc --noEmit` with 0 errors) with 24 working routes and offline sample data fallback.
4. **Master Audit Report:** Read the complete master report in [ATT_FINAL_INDEPENDENT_AUDIT.md](./ATT_FINAL_INDEPENDENT_AUDIT.md) and decision verdict in [ATT_FINAL_AUDIT_GO_NO_GO.md](./ATT_FINAL_AUDIT_GO_NO_GO.md).

---

## ✨ Features

### 🤖 Automatic Time Table Generator
- **Genetic Algorithm** — Optimizes timetables across 100s of generations
- **CSP Solver** — Enforces hard constraints (no conflicts)
- **Smart Scheduling** — Respects faculty availability, leaves, room capacity, lab continuity

### 🔍 Global Smart Search
- Auto-detects entity type (faculty, room, lab, section, subject, department)
- Instantly shows relevant timetable view

### ⚡ Realtime Sync
- All timetable updates instantly broadcast to all connected users via Supabase Realtime

### 👥 Role-Based Access
| Role | Permissions |
|------|-------------|
| Super Admin | Full system access |
| Admin | Manage all entities, generate timetables |
| HOD | View department timetables, approve leaves |
| Faculty | View own timetable, mark attendance |
| Student | View section timetable |

### 📊 Dashboards
- Admin: faculty/student counts, conflict alerts, room utilization, workload charts
- Faculty: today's & weekly timetable, free periods
- Student: daily & weekly timetable

### 📤 Export
- PDF, Excel (XLSX), CSV, Print

### 🎨 UI/UX
- Dark/Light mode
- Drag & Drop timetable editor
- Calendar view
- Mobile responsive
- Inspired by Google Calendar, Notion, Microsoft 365

---

## 🛠️ Tech Stack

| Layer | Technology |
|---|---|
| Frontend | Next.js 16.3.0, React 19.2.8, TypeScript, Tailwind CSS, Recharts, @dnd-kit |
| Backend | FastAPI 0.115+, Python 3.11/3.12, Pydantic V2, python-jose |
| Database | PostgreSQL 15+ (Supabase Cloud), 21 Relational Tables, Row-Level Security |
| AI Engine | Enhanced CSP (MRV + Dynamic LCV), Adaptive Genetic Algorithm, 2-opt Local Search |
| Document Export | jsPDF (A4 Landscape Grid), SheetJS / XLSX (Tabular Spreadsheets) |
| Auth | Supabase Auth |
| Realtime | Supabase Realtime |
| AI | Genetic Algorithm + CSP (custom Python) |
| Drag & Drop | dnd-kit |
| Charts | Recharts |
| Export | jsPDF, xlsx |
| State | Zustand + TanStack Query |
| Container | Docker + Docker Compose |
| CI/CD | GitHub Actions |

---

## 🚀 Quick Start

### Prerequisites
- Node.js 20+
- Python 3.11+
- Docker & Docker Compose
- A [Supabase](https://supabase.com) project

### 1. Clone the repository

```bash
git clone https://github.com/Ganu0124/att-system.git
cd att-system
```

### 2. Set up environment variables

```bash
# Root
cp .env.example .env

# Frontend
cp frontend/.env.example frontend/.env.local

# Backend
cp backend/.env.example backend/.env
```

Fill in your Supabase credentials:

```env
# Supabase
NEXT_PUBLIC_SUPABASE_URL=https://YOUR_PROJECT.supabase.co
NEXT_PUBLIC_SUPABASE_ANON_KEY=your_anon_key
SUPABASE_SERVICE_ROLE_KEY=your_service_role_key

# Backend
DATABASE_URL=postgresql://postgres:PASSWORD@db.YOUR_PROJECT.supabase.co:5432/postgres
SECRET_KEY=your_random_secret_key
```

### 3. Set up the database

Run the SQL migration in your Supabase SQL Editor:

```bash
# Copy contents of scripts/supabase_migration.sql and run in Supabase SQL Editor
# Then run seed data:
# Copy scripts/seed.sql and run in Supabase SQL Editor
```

### 4. Run with Docker Compose (recommended)

```bash
docker compose up --build
```

Access:
- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- API Docs: http://localhost:8000/docs

### 5. Run without Docker (development)

**Backend:**
```bash
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

**Frontend:**
```bash
cd frontend
npm install
npm run dev
```

---

## 📁 Project Structure

```
att-system/
├── frontend/                   # Next.js 15 App
│   ├── app/                    # App Router
│   │   ├── (auth)/            # Login, Register
│   │   ├── dashboard/         # Role dashboards
│   │   ├── timetable/         # Timetable views
│   │   ├── admin/             # Admin panel
│   │   ├── search/            # Global search
│   │   └── analytics/         # Charts & logs
│   ├── components/            # Reusable components
│   ├── lib/                   # Supabase client, utils
│   ├── hooks/                 # Custom React hooks
│   ├── store/                 # Zustand state stores
│   └── types/                 # TypeScript types
│
├── backend/                   # FastAPI Application
│   ├── app/
│   │   ├── api/v1/           # API routes
│   │   ├── core/             # Config, auth, AI engine
│   │   │   └── ai/           # CSP + Genetic Algorithm
│   │   ├── models/           # SQLAlchemy models
│   │   ├── schemas/          # Pydantic schemas
│   │   └── services/         # Business logic
│   └── tests/                # pytest tests
│
├── prisma/                    # Prisma ORM schema
├── scripts/                   # SQL migrations, seed data
├── .github/workflows/         # CI/CD pipelines
├── docker-compose.yml
├── README.md
├── LICENSE
└── .gitignore
```

---

## 🗄️ Database Schema

The system uses 18 tables with full Row Level Security:

- `profiles` — User profiles with roles
- `departments` — Academic departments
- `programs` — Degree programs
- `sections` — Class sections
- `subjects` — Course subjects
- `rooms` — Classrooms and labs
- `faculty_availability` — Weekly availability
- `faculty_leaves` — Leave management
- `time_slots` — Period definitions
- `timetable_versions` — Versioned timetables
- `timetable_entries` — Individual schedule slots
- `conflicts` — Detected conflicts
- `elective_groups` — Simultaneous electives
- `audit_logs` — Action history
- `notifications` — User notifications

---

## 🤖 AI Timetable Generator

### Algorithm

1. **CSP Phase** — Uses backtracking with arc-consistency to create an initial valid timetable
2. **Genetic Algorithm Phase** — Optimizes the CSP solution over generations

### Constraints

**Hard Constraints (must not be violated):**
- No faculty teaching two classes simultaneously
- No room double-booking
- No student section in two places at once
- Lab sessions must be continuous (2+ consecutive slots)

**Soft Constraints (optimized):**
- Max 3 consecutive classes per faculty
- At least one free period per faculty per day
- Balanced workload distribution
- Respect faculty availability preferences

### API Endpoint

```http
POST /api/v1/timetable/generate
{
  "semester": 1,
  "academic_year": "2026-27",
  "sections": ["uuid1", "uuid2"],
  "population_size": 100,
  "generations": 500
}
```

---

## 🔍 Smart Search Examples

| Query | Returns |
|-------|---------|
| `Ganesh` | Faculty timetable for Dr. Ganesh |
| `MCA AI DS A` | Section timetable |
| `Room 302` | Room schedule |
| `AI Lab` | Lab timetable |
| `Machine Learning` | All slots for this subject |

---

## 🧪 Running Tests

```bash
# Backend tests
cd backend
pytest tests/ -v --cov=app

# Frontend type-check
cd frontend
npm run type-check

# Frontend lint
npm run lint
```

---

## 🐳 Docker

```bash
# Build and start all services
docker compose up --build

# Start in background
docker compose up -d

# View logs
docker compose logs -f

# Stop
docker compose down
```

---

## 📝 API Documentation

After starting the backend, visit:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

---

## 🔐 Security

- All secrets via environment variables (never committed)
- Supabase Row Level Security on all tables
- JWT authentication on every protected endpoint
- Input validation with Pydantic
- CORS configured for production domains

---

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/my-feature`)
3. Commit changes (`git commit -m 'feat: add my feature'`)
4. Push and open a PR

---

## 📄 License

MIT License — see [LICENSE](./LICENSE) for details.
