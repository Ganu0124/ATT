# ATT 2.0: SYSTEM BOUNDARIES & KNOWN LIMITATIONS REPORT
**Institution:** Amrita Vishwa Vidyapeetham, Mysuru Campus  
**Project:** Automatic Timetable Generator 2.0 (ATT 2.0)  
**Workspace:** `D:\ATT`  
**Document ID:** `25_KNOWN_LIMITATIONS.md`  
**Classification:** Operational Reference & Architecture Constraints  
**Date:** November 2026  

---

## 1. ENVIRONMENTAL & INFRASTRUCTURE BOUNDARIES

1. **DNS Dependency for Cloud Production:**
   - Public routing and automated TLS certificate issuance (Let's Encrypt / ACME) depend strictly on active DNS `A` records for `att.amrita.edu` and `att-api.amrita.edu`. Until Campus ICT provisions these zone records, the system must operate on campus intranet IP addresses.

2. **Strict Production Fail-Safe Database Policy:**
   - In production mode (`ENVIRONMENT=production` and `ALLOW_OFFLINE_FALLBACK=False`), if the remote Supabase database connection fails, the application **strictly refuses** to switch silently to local or synthetic data. It logs an operational error and returns `HTTP 503 Service Unavailable`. This guarantees that corrupted or stale local data can never be mistaken for real production records.

3. **Windows Task Scheduler Initial Elevation:**
   - Automatic registration of daily database backups requires one-time elevated Administrator privileges (`schtasks /create`). Non-elevated deployment environments must rely on manual invocation of `ATT_POSTGRES_BACKUP.ps1`.

---

## 2. COMPUTATIONAL & OPTIMIZATION LIMITS

1. **Single-Node Optimization Scaling:**
   - The hybrid CSP+GA engine performs sub-second optimization (< 1.5s) for up to ~150 curricular sessions per solve.
   - For campus-wide schedules exceeding 600 sessions, the engine utilizes departmental decomposition, scheduling each department in parallel while synchronizing shared faculty and common auditorium constraints.

2. **Faculty Availability Granularity:**
   - Faculty availability is modeled at 1-hour time-slot resolution (08:30 – 16:30). Sub-hourly availability (e.g., 09:15 – 09:45) is not supported and snaps to the nearest enclosing master period.

---

## 3. CLIENT BROWSER & HARDWARE REQUIREMENTS

1. **Interactive Timetable Editor:**
   - The drag-and-drop grid requires modern HTML5 Drag and Drop / Pointer Events support. Supported browsers: Google Chrome 110+, Mozilla Firefox 115+, Apple Safari 16+, Microsoft Edge 110+.
2. **Mobile Screen Constraint:**
   - While personal student and faculty schedules render responsively on mobile viewports (375px+), the administrative drag-and-drop master editor requires a desktop or tablet viewport (minimum width 1024px) for full visual matrix manipulation.
