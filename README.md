# 🎓 AI-Powered College Timetable Management System

[![CI](https://github.com/YOUR_USERNAME/att-system/actions/workflows/ci.yml/badge.svg)](https://github.com/YOUR_USERNAME/att-system/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](./LICENSE)
[![Next.js](https://img.shields.io/badge/Next.js-15-black)](https://nextjs.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115-009688)](https://fastapi.tiangolo.com)
[![Supabase](https://img.shields.io/badge/Supabase-PostgreSQL-3ECF8E)](https://supabase.io)

A production-ready, AI-powered automatic college timetable management system with conflict-free scheduling using Constraint Satisfaction Problems (CSP) and Genetic Algorithms.

---

## ✨ Features

### 🤖 AI Timetable Generator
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
|-------|-----------|
| Frontend | Next.js 15, React 18, TypeScript, Tailwind CSS |
| Backend | FastAPI, Python 3.11, SQLAlchemy |
| Database | PostgreSQL (Supabase) |
| ORM | Prisma (frontend), SQLAlchemy (backend) |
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
git clone https://github.com/YOUR_USERNAME/att-system.git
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
