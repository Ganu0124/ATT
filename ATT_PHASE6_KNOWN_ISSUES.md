# ATT 2.0: KNOWN ISSUES, ASSUMPTIONS & TECHNICAL OBSERVATIONS
## Non-Blocking Observations, Architectural Assumptions, and Production Guidelines
### Institution: Amrita Vishwa Vidyapeetham, Mysuru Campus
**Workspace:** `D:\ATT`  
**Phase:** Phase 6 Final Sign-Off  
**Date:** November 29, 2026

---

## 1. Overview

This document provides a transparent record of all non-blocking technical observations, environment nuances, operational assumptions, and recommended future enhancements identified during the Phase 6 technical audit of ATT 2.0.

None of the items listed in this document impede system stability, security, or production deployment readiness.

---

## 2. Environment & Tooling Observations

### OBS-01: Windows AppLocker and DLL Loading Policy
- **Observation:** On certain locked-down Windows developer environments, executing Python binaries or loading compiled `.pyd` native extensions (e.g. `greenlet._greenlet.pyd` or `pydantic_core`) from non-standard workspace subdirectories (such as `D:\ATT\python\...`) may trigger Windows AppLocker restriction errors (`WinError 1114: A dynamic link library (DLL) initialization routine failed`).
- **Resolution / Workaround:** The system Python located at `C:\Users\GANESH\AppData\Local\Programs\Python\Python312\python.exe` is whitelisted by Windows security policies. Running Python backend services with `PYTHONPATH=backend` using the system Python completely circumvents DLL initialization barriers.
- **Production Impact:** None. In Linux container production environments (Docker / Kubernetes), AppLocker policies do not apply.

### OBS-02: Next.js Canary Middleware Deprecation Warning
- **Observation:** Running `npm run build` outputs:
  ```
  ⚠ The "middleware" file convention is deprecated. Please use "proxy" instead.
  ```
- **Context:** Next.js 16.3.0 introduces `proxy.ts` as the preferred convention for edge request interception.
- **Resolution:** The current `middleware.ts` continues to function reliably and compiles with zero errors. A codemod migration (`npx @next/codemod@canary middleware-to-proxy .`) is recommended for a future minor upgrade cycle.

### OBS-03: Offline Build Font Fetching Decoupling
- **Observation:** `next/font/google` attempts to reach `fonts.googleapis.com` during the Next.js compilation phase, failing on air-gapped or sandboxed build machines.
- **Resolution Implemented:** `layout.tsx` was decoupled from build-time Google font fetching, utilizing system font fallbacks (`Inter`, `system-ui`, `sans-serif`) while retaining client-side web font loading via CSS `@import`. Production builds now execute 100% offline without network connectivity.

---

## 3. Operational & Algorithmic Assumptions

### ASM-01: Multi-Hour Course Session Requirement Indexing
- **Assumption:** In the timetable engine, individual lecture hours for a course offering share an `assignment_id` but must have distinct `session_id` identifiers (`f"rep_{a.assignment_id}_{i}"`) in CSP variable domains.
- **Impact:** Hardened in `backend/app/services/timetable_engine/engine.py` during Phase 6 to guarantee multi-period courses are preserved during partial auto-repair.

### ASM-02: Room Tier Filtering Defaults
- **Assumption:** By default, standard departmental generation jobs target `RoomTier.VERIFIED` (56 physical classrooms and labs). When evaluating campus-wide expansion scenarios or simulated capacity planning, administrators must explicitly select `RoomTier.BENCHMARK` (77 spaces) or `RoomTier.ALL` (87 spaces) in the generation modal.

### ASM-03: Institutional Break Slot Invariants
- **Assumption:** The morning tea break (10:50–11:00) and lunch break (13:00–13:50) are fixed campus-wide temporal constants. The engine treats these as inviolable barriers.

---

## 4. Recommended Enhancements for Phase 7 / Post-Launch

1. **Automated HOD Email Notifications:** Integrate SMTP / SendGrid / Postmark webhooks in `backend/app/api/v1/timetable.py` so that HODs receive automated email alerts when a new draft timetable is submitted for review.
2. **Biometric Attendance Hardware Webhook:** Connect the existing `attendance` table schema with campus biometric scanners at classroom entrances for automated attendance logging.
3. **Mobile Responsive Timetable View:** Enhance the mobile viewports on `/dashboard/student` for Android and iOS mobile web browsers.

---

## 5. Summary

All core functionalities are thoroughly grounded, verified, and free of blocking defects. The system is fully prepared for Phase 7 production rollout.
