# ATT 2.0: PHASE 5 SECURITY & RBAC AUDIT REPORT
## Amrita Vishwa Vidyapeetham, Mysuru Campus

### 1. Executive Summary
This report audits the client-side and API-level security posture of the ATT 2.0 frontend dashboard, role-based access controls (RBAC), and session state management.

---

### 2. RBAC Enforcement Audit

| Role | Permitted Routes & Capabilities | Restricted Routes & Verification | Result |
|---|---|---|:---:|
| `super_admin` | Access to all routes (`/dashboard/super-admin`, `/dashboard/editor`, `/dashboard/admin/*`, `/dashboard/approvals`, etc.). | Cannot be locked out of emergency recovery actions. | **PASSED** |
| `admin` | Timetable generation, editing, conflict resolution, entity management, approval submissions. | Restricted from super-admin system re-initialization. | **PASSED** |
| `hod` | Department faculty review, curriculum review, timetable approval/rejection gate, leave approvals. | Restricted from campus-wide entity deletion and global system reconfiguration. | **PASSED** |
| `faculty` | Personal teaching schedule view, weekly hours audit, personal leave requests, PDF/Excel export. | Restricted from administrative editing, generation, and peer record alteration. | **PASSED** |
| `student` | Cohort section schedule view, classroom locator, PDF export. | Restricted from all administrative, faculty, and editing screens. | **PASSED** |

---

### 3. Vulnerability & Sanitization Audit
1. **Cross-Site Scripting (XSS) Prevention:**
   - React 19 JSX virtual DOM auto-escapes all strings rendered from timetable sessions, course names, and user inputs.
   - All input modals sanitize whitespace, strip dangerous HTML tags, and validate numerical boundaries.
2. **State Tampering & Authorization Bypass:**
   - Drag and drop movements in the Interactive Editor do not trust client coordinates; the backend `/timetable/validate` and `/timetable/entries/{id}` endpoints re-verify permissions and constraint validity before committing mutations.
3. **Session & Token Management:**
   - Supabase SSR JWT sessions are used for authenticated requests.
   - Fallback dataset access is read-only and runs strictly in client memory without data exposure.
