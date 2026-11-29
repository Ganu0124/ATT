# ATT 2.0: PHASE 7 KNOWN ISSUES, ASSUMPTIONS & POST-LAUNCH ROADMAP
## Non-Blocking Technical Observations, Environment Nuances, and Recommended Enhancements
### Institution: Amrita Vishwa Vidyapeetham, Mysuru Campus
**Workspace:** `D:\ATT`  
**Phase:** 7 of 7  
**Date:** November 29, 2026  
**Status:** ALL ISSUES NON-BLOCKING — CLEARED FOR ROLLOUT

---

## 1. Overview

This document provides a transparent, comprehensive record of all non-blocking technical observations, operational assumptions, and post-launch roadmap recommendations identified during the final Phase 7 deployment audit.

Zero critical or blocking defects remain in the codebase.

---

## 2. Technical Observations & Environment Guidelines

### OBS-01: Windows AppLocker and Python Native Extensions
- **Observation:** On Windows workstations managed under corporate AppLocker policies, loading compiled `.pyd` native extensions from non-standard workspace paths (`D:\ATT\python\...`) may trigger `WinError 1114: A dynamic link library (DLL) initialization routine failed`.
- **Guideline:** Development and test runs on Windows developer machines should use the system Python (`C:\Users\GANESH\AppData\Local\Programs\Python\Python312\python.exe`) with `PYTHONPATH=backend`.
- **Production Impact:** None. Linux container deployments (`python:3.11-slim`) do not use Windows DLLs.

### OBS-02: Next.js Canary Middleware Deprecation Notice
- **Observation:** Next.js 16.3.0 outputs: `⚠ The "middleware" file convention is deprecated. Please use "proxy" instead.`
- **Guideline:** The current `middleware.ts` runs cleanly and generates zero errors. When Next.js 17 is released, execute `npx @next/codemod@canary middleware-to-proxy .` to adopt the new convention.

### OBS-03: Offline Build Font Fallback
- **Observation:** `next/font/google` attempts to reach `fonts.googleapis.com` during `next build`, failing in offline environments.
- **Guideline:** Resolved in `frontend/app/layout.tsx` by using system-ui font fallbacks during build time and CSS `@import` for live browser font fetching.

---

## 3. Operational Assumptions

1. **Room Tier Filtering:** By default, standard departmental generation jobs target `RoomTier.VERIFIED` (56 physical classrooms and labs). For campus expansion simulations, administrators explicitly select `RoomTier.BENCHMARK` (77 spaces) or `RoomTier.ALL` (87 spaces).
2. **Break Period Invariants:** Morning Tea Break (10:50–11:00) and Lunch Break (13:00–13:50) are inviolable institutional constants. No lecture or lab may ever overlap with these intervals.
3. **Faculty Contact Hours:** The maximum weekly contact hours for faculty is capped at 18 hours.

---

## 4. Post-Launch Roadmap Enhancements

1. **Automated SMS / Push Notifications:** Integrate campus SMS gateway for real-time room change alerts.
2. **Biometric Entrance Attendance Integration:** Ingest automated biometric attendance logs from RFID/biometric readers outside classrooms.
3. **Student Mobile App:** Wrap the Next.js responsive web application as a progressive web app (PWA) or Flutter/React Native mobile wrapper.
