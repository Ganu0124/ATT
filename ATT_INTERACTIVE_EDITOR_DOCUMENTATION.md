# ATT 2.0: INTERACTIVE DRAG-AND-DROP TIMETABLE EDITOR
## Amrita Vishwa Vidyapeetham, Mysuru Campus

### 1. Architecture & Technology Stack
The Interactive Timetable Editor (`frontend/app/dashboard/editor/page.tsx`) provides manual scheduling adjustments with real-time constraint validation and AI-assisted auto-repair.

- **DND Engine:** `@dnd-kit/core` (modern pointer/touch event handling with hardware acceleration).
- **State Architecture:** TanStack Query + local optimistic state cache.
- **Constraint Validator:** Real-time backend `/timetable/validate` check on drag completion.
- **Optimization Bridge:** Backend `/timetable/repair` endpoint (minimal-perturbation local search solver).

---

### 2. Core Capabilities

#### 1. Drag and Drop Rescheduling
- Users can click and drag any unlocked session card from one time-slot cell to another.
- Droppable cells highlight dynamically (`border-indigo-400`, `bg-indigo-500/10`) when hovered with a valid draggable item.
- The drag preview renders with elevated shadow and translucency via `<DragOverlay />`.

#### 2. Session Locking & Pinning (`is_locked`)
- Every session card includes a lock toggle button (🔒 / 🔓).
- **Locked Sessions:**
  - Render with distinct amber styling (`bg-amber-500/10 border-amber-500/30`).
  - Cannot be dragged or rescheduled manually.
  - Are treated as immutable constants by the Phase 4 engine during automated regeneration or repair operations.
- Ideal for fixed institutional commitments (e.g., Campus Placement training, invited guest lectures, fixed lab sessions).

#### 3. Real-Time Constraint Collision Prevention
- On dropping a session into a target cell, the editor executes an asynchronous validation call:
  - Checks **Faculty Double-Booking (H1)**.
  - Checks **Room Collision (H2)**.
  - Checks **Section Cohort Clash (H3)**.
  - Checks **Faculty Max Consecutive Hours (H4)**.
  - Checks **Break Boundary Protection (H17)**.
- If a constraint violation is detected:
  - The drop is rejected.
  - The **Constraint Collisions Modal** opens automatically, detailing the exact rule broken (e.g., `FACULTY_BUSY: Dr. Rajesh Kumar is already assigned to MCA AI DS A in Room 302 at 09:50-10:50`).
  - The user is prompted to run **Phase 4 Auto-Repair**.

#### 4. Phase 4 Minimal-Perturbation Auto-Repair
- Solves manual scheduling dilemmas automatically.
- Calls `/api/v1/timetable/repair` with locked session coordinates preserved.
- Employs hill-climbing search to find the minimal number of slot swaps required to eliminate all hard violations.

#### 5. Session Reassignment Modal
- Clicking on any session card opens the Reassignment Modal:
  - Reassign to a different Classroom or Laboratory.
  - Reassign to an alternate eligible Faculty Member.
  - Change session type or duration.
