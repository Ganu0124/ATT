# ATT 2.0: INSTITUTIONAL HANDOVER & STAKEHOLDER SIGN-OFF CHECKLIST
**Project:** Automatic Timetable Generator 2.0 (ATT 2.0)  
**Institution:** Amrita Vishwa Vidyapeetham, Mysuru Campus  
**File Location:** `D:\ATT\handover\ATT_INSTITUTIONAL_HANDOVER_CHECKLIST.md`  
**Revision:** 2.0.0 (Production Handover Edition)  
**Date:** November 2026  

---

## 1. Handover Governance Instructions

This document establishes formal institutional accountability across all operational and academic roles prior to live campus activation.

**Instructions for Signatories:**
1. Review the specific checklist items pertaining to your designated role.
2. Confirm that all prerequisite verification actions and documentation have been satisfied.
3. Sign, date, and provide any operational comments in your designated sign-off block.
4. Return the completed physical or digitally signed copy to the Project Governance Committee.

*(Note: In accordance with audit standards, all signature, date, and name fields are strictly left blank for actual human execution).*

---

## 2. Stakeholder Handover Checklists

### 2.1 Project Owner / Executive Sponsor Checklist
- [ ] Platform architecture and algorithmic design verified against institutional scheduling policies.
- [ ] Phase 1 through Phase 8 deliverables inspected and approved.
- [ ] Three-pillar decision framework reviewed (Technical Readiness: GO; Public: CONDITIONAL GO; Rollout: PILOT ONLY).
- [ ] Budget and institutional resource allocation confirmed for cloud infrastructure and maintenance.

```
Name:         _____________________________________________________________
Designation:  _____________________________________________________________
Department:   _____________________________________________________________
Signature:    _____________________________________________________________
Date:         YYYY-MM-DD
Comments:     _____________________________________________________________
```

---

### 2.2 Campus IT Director Checklist
- [ ] Windows Server host verified with Python 3.12, Node.js v20+, and Caddy reverse proxy.
- [ ] SSL certificates active for `att.amrita.edu` and `att-api.amrita.edu`.
- [ ] Windows Task Scheduler daily database backup task registered and verified (`02:00 AM`).
- [ ] Security incident response procedures and credential rotation protocol reviewed.

```
Name:         _____________________________________________________________
Designation:  _____________________________________________________________
Department:   _____________________________________________________________
Signature:    _____________________________________________________________
Date:         YYYY-MM-DD
Comments:     _____________________________________________________________
```

---

### 2.3 Supabase Cloud Administrator Checklist
- [ ] Supabase project instance configured with active PostgreSQL 15 and PostgREST.
- [ ] Historically committed credentials in commit `a3d890b` rotated in Supabase Dashboard.
- [ ] Database connection pool limits configured for concurrent backend traffic.
- [ ] API gateway access logs enabled for security monitoring.

```
Name:         _____________________________________________________________
Designation:  _____________________________________________________________
Department:   _____________________________________________________________
Signature:    _____________________________________________________________
Date:         YYYY-MM-DD
Comments:     _____________________________________________________________
```

---

### 2.4 Database Administrator (DBA) Checklist
- [ ] Schema migration verified across all 21 tables via `verify_database_integrity.py`.
- [ ] Row Level Security (RLS) least-privilege SQL script executed in Supabase SQL Editor.
- [ ] Verified that no broad permissions (`GRANT ALL TO anon`) or RLS disablements exist.
- [ ] Backup snapshot script (`backup_db.ps1`) tested with 30-day retention pruning.

```
Name:         _____________________________________________________________
Designation:  _____________________________________________________________
Department:   _____________________________________________________________
Signature:    _____________________________________________________________
Date:         YYYY-MM-DD
Comments:     _____________________________________________________________
```

---

### 2.5 Academic Dean Checklist
- [ ] Academic calendar term boundaries (Odd Term 2026-27) confirmed.
- [ ] Bell schedule intervals and mandatory break times (10:50–11:10 and 13:00–14:00) verified.
- [ ] Faculty weekly maximum teaching load caps (18h Assistant Prof, 14h Associate Prof, 12h Prof) approved.
- [ ] CSE Operational Pilot scope (BCA, MCA, B.Tech CSE S1/3/5) formally authorized.

```
Name:         _____________________________________________________________
Designation:  _____________________________________________________________
Department:   _____________________________________________________________
Signature:    _____________________________________________________________
Date:         YYYY-MM-DD
Comments:     _____________________________________________________________
```

---

### 2.6 Department Head (HOD - Computer Science) Checklist
- [ ] Departmental course catalog, credits, and laboratory requirements verified.
- [ ] Faculty teaching allocations and section student counts validated.
- [ ] Generated draft timetable reviewed with 0 hard violations and acceptable soft scores.
- [ ] Timetable approval and rejection workflows tested in `/dashboard/approvals`.

```
Name:         _____________________________________________________________
Designation:  _____________________________________________________________
Department:   _____________________________________________________________
Signature:    _____________________________________________________________
Date:         YYYY-MM-DD
Comments:     _____________________________________________________________
```

---

### 2.7 Timetable Coordinator Checklist
- [ ] Completed Tier 1 Administrator Training (2 Hours).
- [ ] Master data management (Rooms, Sections, Subjects, Faculty) tested.
- [ ] Timetable engine execution, drag-and-drop editor, and automated conflict repair verified.
- [ ] PDF and Excel export features verified for notice board distribution.

```
Name:         _____________________________________________________________
Designation:  _____________________________________________________________
Department:   _____________________________________________________________
Signature:    _____________________________________________________________
Date:         YYYY-MM-DD
Comments:     _____________________________________________________________
```

---

### 2.8 Faculty Representatives Checklist
- [ ] Completed Tier 3 Faculty Practical Workshop (45 Minutes).
- [ ] Personal timetable view, classroom locations, and weekly teaching loads verified.
- [ ] Leave application and schedule conflict reporting procedures tested.
- [ ] Printable PDF schedule generation verified.

```
Name:         _____________________________________________________________
Designation:  _____________________________________________________________
Department:   _____________________________________________________________
Signature:    _____________________________________________________________
Date:         YYYY-MM-DD
Comments:     _____________________________________________________________
```
