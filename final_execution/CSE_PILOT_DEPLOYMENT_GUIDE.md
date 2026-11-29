# Amrita Vishwa Vidyapeetham, Mysuru Campus
## ATT 2.0: Supervised CSE Departmental Pilot Deployment Guide
**Document Identifier:** `ATT-GUIDE-PILOT-001`  
**Target Environment:** Campus Intranet / Local Staging Server  
**Pilot Target:** Department of Computer Science (DEP_CS) – Semester 1 (71 Sessions)  
**Branch:** `release/att-2.0`  
**Classification:** Operational Deployment Guide  
**Status:** READY FOR OPERATIONAL ROLLOUT

---

## 1. Pilot Objectives and Scope

### 1.1 Objective
The purpose of the Supervised CSE Departmental Pilot is to transition ATT 2.0 into live campus operation under controlled supervision. This pilot validates timetable generation, conflict detection, room utilization, and mobile accessibility for real students and faculty before campus-wide rollout.

### 1.2 Pilot Boundaries
- **Academic Unit:** Department of Computer Science (DEP_CS), School of Computing.
- **Academic Semester:** Academic Year 2026–2027, Odd Semester (Semester 1).
- **Workload Scope:** 71 academic teaching sessions (Theory, Laboratory, Tutorial, Electives).
- **Participating Cohort:** 20 student sections (~920 enrolled students).
- **Participating Instructors:** 22 faculty members, led by Head of Department Dr. Manohar N.
- **Physical Spaces:** 15 verified campus rooms (6 Classrooms, 7 Computer Labs, 1 Seminar Hall, 1 Auditorium).
- **Pilot Duration:** 4 weeks of continuous academic monitoring.

---

## 2. Infrastructure & Network Architecture

### 2.1 Hardware Requirements (Campus Staging Host)
- **Processor:** Intel Core i5/i7 (8th Gen or newer) or AMD Ryzen 5/7 (4+ physical cores).
- **Memory (RAM):** Minimum 8 GB (16 GB recommended for multi-user concurrent loads).
- **Storage:** 20 GB available SSD space (Fast SQLite/PostgreSQL WAL operations).
- **Operating System:** Windows Server / Windows 11 / Ubuntu Server 22.04 LTS.

### 2.2 Network & Access Topology
- **Deployment Mode:** Campus Intranet Private Hosting.
- **Frontend URL:** `http://10.x.x.50:3000` (or `http://localhost:3000` on staging host).
- **Backend API URL:** `http://10.x.x.50:8000` (FastAPI Swagger docs at `/docs`).
- **Database:** Local high-performance SQLite engine (`D:\ATT\att.db`) with offline fallback enabled (`ALLOW_OFFLINE_FALLBACK=True`), decoupling pilot operation from external cloud outages.

---

## 3. Step-by-Step Installation & Startup

### Step 1: Clone and Checkout Release Branch
```bash
cd D:\ATT
git checkout release/att-2.0
git status
```
*Expected: On branch `release/att-2.0`, working tree clean.*

### Step 2: Configure Pilot Environment Variables
Ensure `.env` in `D:\ATT` contains the verified pilot staging settings:
```ini
ENVIRONMENT=staging
DEBUG=False
ALLOW_OFFLINE_FALLBACK=True
LOCAL_DB_PATH=D:\ATT\att.db
NEXT_PUBLIC_API_URL=http://localhost:8000
PORT=3000
```

### Step 3: Initialize Database & Verify Schema
Verify local database tables and relational integrity:
```powershell
python -c "import sqlite3; conn=sqlite3.connect('D:/ATT/att.db'); print('Integrity:', conn.cursor().execute('PRAGMA integrity_check').fetchone()[0])"
```
*Expected Output: `Integrity: ok` (30 tables populated).*

### Step 4: Start Backend API Services (Port 8000)
Open a dedicated terminal window:
```powershell
cd D:\ATT\backend
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```
*Verification: Open `http://localhost:8000/health` -> `{"status":"healthy","version":"2.0.0"}`.*

### Step 5: Start Frontend Application (Port 3000)
Open a second dedicated terminal window:
```powershell
cd D:\ATT\frontend
npm run dev
```
*Verification: Open `http://localhost:3000` in Google Chrome or Microsoft Edge.*

---

## 4. Role-Based Quick-Start Guides

### 4.1 System Administrator Quick-Start
1. **Access Admin Portal:** Navigate to `http://localhost:3000/login` and authenticate with administrator credentials.
2. **Verify Curriculum:** Navigate to `/admin/subjects` to confirm all 40 pilot subjects (credit hours, lecture/lab split) are active.
3. **Verify Rooms:** Navigate to `/admin/rooms` to confirm classroom seating capacities and computer lab counts.
4. **Trigger Daily Backup:** Ensure the scheduled backup task is active (runs at 02:00 AM daily).

### 4.2 Head of Department (HOD) Quick-Start
1. **Generate Master Schedule:**
   - Navigate to `/hod/generate`.
   - Select Academic Year `2026-2027`, Semester `1`.
   - Set Random Seed to `42` (ensures reproducible baseline).
   - Click **"Generate Timetable"** (Engine resolves 71 sessions in ~1.5s).
2. **Review Conflict Dashboard:**
   - Confirm **0 Hard Violations** across H1–H20.
   - Inspect soft constraint distribution (room utilization, faculty gaps).
3. **Lock Critical Sessions:**
   - If senior faculty or combined electives require fixed timing, click the **Lock** icon on those slots.
4. **Publish Schedule:**
   - Click **"Publish Timetable"** to make schedules visible to instructors and students.

### 4.3 Teaching Faculty Quick-Start
1. **Access My Schedule:** Navigate to `http://localhost:3000/faculty/dashboard`.
2. **Review Weekly Grid:** Verify your personal lectures, labs, and assigned room numbers.
3. **Submit Unavailability or Leave:**
   - Click `/faculty/availability`.
   - Mark recurring research windows or approved university committee commitments.
4. **Report Conflict:**
   - If any room mismatch or consecutive overload occurs, click **"Flag Issue to HOD"**.

### 4.4 Student Quick-Start
1. **Access Class Schedule:** Open `http://localhost:3000/student/timetable` from any campus workstation or mobile browser.
2. **Select Section:** Choose your cohort (e.g. `BCA-Sem1-A`).
3. **Verify Times & Locations:** View daily lectures, lab locations, and break times.
4. **Export Options:** Click **"Download PDF"** or **"Add to Google Calendar"** for offline access.

---

## 5. Daily Evaluation Checklist for Pilot Coordinators

The CSE Pilot Coordinator (designated Assistant Professor) must complete the following daily audit:

| Time of Day | Inspection Item | Verification Procedure | Expected Outcome |
| :--- | :--- | :--- | :--- |
| **08:15 AM** | System Availability Check | Probe `http://localhost:8000/health` and frontend | Status 200 OK, latency <100ms |
| **08:30 AM** | Daily Backup Verification | Check `D:\ATT\backups\` for previous night's dump | Valid `.db` snapshot + `.sha256` |
| **11:00 AM** | Morning Break Compliance | Verify zero classes scheduled during 10:30–11:00 AM | H12 enforced, break clear |
| **01:30 PM** | Lunch Break Compliance | Verify zero classes scheduled during 13:00–14:00 PM | H12 enforced, lunch clear |
| **04:30 PM** | Lab Session Continuity | Audit 2-hour afternoon lab sessions (14:00–16:00) | Contiguous slots, PC availability |
| **05:15 PM** | Faculty Feedback Review | Check feedback queue in `/admin/feedback` | Zero unresolved hard collisions |

---

## 6. Incident Escalation & Response Procedure

In the event of an operational disruption or software defect during the pilot:

```
[Severity 1: System Outage / Hard Collision]
       │
       ▼
Immediate Phone Alert to Lead Engineer (Response: < 15 mins)
       │
       ▼
Switch to Read-Only Cached Mode / Restore DB Replica (< 30 mins)
       │
       ▼
Notification to HOD & Associate Dean
```

### Escalation Directory:
- **Level 1 (Field Support):** CSE Timetable Coordinator — Internal Campus Ext: `4210`
- **Level 2 (Systems & Database):** Lead Backend / Database Engineer — Mobile: Authorized Personnel Only
- **Level 3 (Campus Infrastructure):** Campus ICT Network Operations Center (NOC) — Ext: `4000`
- **Level 4 (Institutional Authority):** Dr. Manohar N. (HOD, Computer Science) / Associate Dean

---

## 7. Pilot Success & Acceptance Criteria

The pilot will be certified successful and recommended for campus-wide rollout upon achieving the following criteria over the 4-week pilot period:

1. **Hard Constraint Integrity:** **0** hard collisions reported in production timetables throughout the pilot.
2. **System Availability:** **≥ 99.5%** uptime during active teaching hours (08:00 AM – 06:00 PM, Monday–Friday).
3. **Human UAT Completion:** 100% pass rate on all 16 Critical UAT test cases in `CSE_PILOT_HUMAN_UAT.xlsx`.
4. **User Satisfaction:** **≥ 90%** positive feedback from participating CSE faculty and student cohorts.
5. **Data Backup Fidelity:** 100% daily backup success rate with zero corrupted snapshot files.
