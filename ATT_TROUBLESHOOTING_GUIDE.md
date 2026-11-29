# ATT 2.0: SYSTEM TROUBLESHOOTING & ERROR RESOLUTION GUIDE
## Diagnostic Procedures, Known Failure Modes, Error Codes, and Step-by-Step Resolutions
### Institution: Amrita Vishwa Vidyapeetham, Mysuru Campus
**Workspace:** `D:\ATT`  
**Target Audience:** System Administrators, IT Support Staff, Department Schedulers  
**Date:** November 29, 2026

---

## 1. Quick Diagnostic Flowchart

```
[Issue Reported]
       │
       ├─► Can users access http://localhost:3000 ?
       │      ├─► NO: Check Next.js container (docker logs att_frontend)
       │      └─► YES: Proceed to API check
       │
       ├─► Does http://localhost:8000/health return 200 OK?
       │      ├─► NO: Check FastAPI container (docker logs att_backend)
       │      └─► YES: Proceed to DB check
       │
       ├─► Does http://localhost:8000/ready return "database: connected"?
       │      ├─► NO: Check Supabase network connection and DATABASE_URL
       │      └─► YES: Issue is domain/constraint specific
```

---

## 2. Common Error Scenarios & Solutions

### Error 1: "Windows AppLocker / WinError 1114: DLL Initialization Failed"
- **Symptom:** Executing python in `D:\ATT\python\...` fails with `WinError 1114: A dynamic link library (DLL) initialization routine failed`.
- **Root Cause:** Windows corporate security policies block loading compiled `.pyd` native binaries (like `pydantic_core` or `greenlet`) from non-whitelisted workspace directories.
- **Solution:** Use the system Python installed in the user directory (`C:\Users\GANESH\AppData\Local\Programs\Python\Python312\python.exe`) which is whitelisted by Windows policies:
  ```bash
  python -m unittest discover -s backend/tests -p "test_*.py"
  ```

### Error 2: "next/font: Failed to fetch Inter from Google Fonts"
- **Symptom:** `npm run build` fails during compilation when building offline or inside a sandboxed environment.
- **Root Cause:** `next/font/google` attempts to reach `fonts.googleapis.com` during the build phase.
- **Solution:** The frontend layout has been decoupled from build-time Google font fetching in `frontend/app/layout.tsx`. System font fallbacks (`Inter`, `system-ui`, `sans-serif`) are used during compilation, while client-side web fonts are loaded via CSS `@import` when online.

### Error 3: "HTTP 403 Forbidden: Insufficient permissions"
- **Symptom:** User cannot access administrative endpoints or pages.
- **Root Cause:** The logged-in user profile has a role other than the one required by the endpoint.
- **Solution:**
  1. Inspect user profile in the database:
     ```sql
     SELECT id, email, role FROM public.profiles WHERE email = 'user@amrita.edu';
     ```
  2. If the user is an authorized administrator or HOD, update their role:
     ```sql
     UPDATE public.profiles SET role = 'admin' WHERE email = 'user@amrita.edu';
     ```

### Error 4: "Generation Completed with Hard Violations (Infeasible Criteria)"
- **Symptom:** `engine.generate()` returns `success=False` with messages such as `H13_WORKLOAD_EXCEEDED` or `H6_ROOM_CAPACITY_EXCEEDED`.
- **Root Cause:** Academic input data has impossible constraint demands (e.g. 25 hours assigned to a single faculty member, or a 70-student section assigned to a 40-seat classroom).
- **Solution:**
  1. Inspect the diagnostic summary returned in the generation response.
  2. Adjust subject assignments or allocate larger lecture halls (e.g. select `RoomTier.BENCHMARK` or `RoomTier.VERIFIED`).
  3. Re-execute generation.

### Error 5: "Locked Assignments Infeasible: Mutual Collisions Detected"
- **Symptom:** Auto-repair fails with: `LOCKED ASSIGNMENTS INFEASIBLE: User-specified locked slots contain mutual collisions`.
- **Root Cause:** An administrator manually locked two different sessions into the exact same room and time slot, making it mathematically impossible for any solver to find a valid placement without violating user locks.
- **Solution:**
  1. Open the Interactive Editor (`/dashboard/editor`).
  2. Unlock at least one of the colliding sessions.
  3. Trigger **Auto-Repair** again.

### Error 6: "Cannot Move Session: Timetable Version is Published"
- **Symptom:** Dragging a session in the editor returns HTTP 400 Bad Request.
- **Root Cause:** Once a timetable is marked `published`, sessions become immutable to prevent disruptions to active campus classes.
- **Solution:**
  1. If revisions are required, the Administrator must create a new draft version:
     `POST /api/v1/timetable/versions/{id}/clone` or submit a new draft.
  2. Alternatively, archive the published version before making modifications.

---

## 3. Support Contacts & Escalation Matrix

- **Campus IT Helpdesk:** `ithelpdesk@amrita.edu` (Ext: 4401)
- **Timetable Committee Secretary:** `timetable.committee@my.amrita.edu`
- **Lead DevOps Engineer:** Available via institutional Slack / Teams `#att-operations`.
