# ATT 2.0: NOTIFICATION CENTER & REAL-TIME ALERTS
## Amrita Vishwa Vidyapeetham, Mysuru Campus

### 1. Overview
The Notification Center (`frontend/app/dashboard/notifications/page.tsx`) handles system notifications, conflict warnings, approval requests, and publication announcements across all user roles.

---

### 2. Notification Channels & Types

| Type | Badge | Description | Trigger Event |
|---|---|---|---|
| `conflict` | Rose (`badge-danger`) | Critical constraint collision detected in draft schedule. | Hard violation detected during drag & drop or engine generation. |
| `approval` | Amber (`badge-warning`) | Timetable submitted for HOD review or revision requested. | Admin submits draft or HOD rejects/approves draft. |
| `publication` | Purple (`badge-accent`) | Official semester timetable published for student/faculty body. | Super Admin marks timetable version as published. |
| `leave` | Blue (`badge-info`) | Faculty leave application submitted, approved, or rejected. | Faculty submits leave or HOD acts on leave request. |

---

### 3. Architecture
- Powered by Supabase Realtime WebSocket subscriptions (`useRealtime` hook in `frontend/hooks/useRealtime.ts`).
- Provides immediate desktop/browser notifications without manual polling.
- Supports single-click "Mark All as Read" and direct action URL redirection (e.g., clicking an approval notification opens the exact draft in the approval gate).
