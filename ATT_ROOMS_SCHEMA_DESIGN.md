# ATT 2.0: Rooms Table Schema Improvement & Architectural Design
**Institution**: Amrita Vishwa Vidyapeetham, Mysuru Campus  
**Project**: Automatic Timetable Generator (ATT)  
**Deliverable**: Task 7 — Additive Room Schema Design  
**Status**: DESIGN COMPLETE (Proposals Ready for Admin Review)  

---

## 1. Existing Schema Analysis

The current `rooms` table in `scripts/supabase_migration.sql` was created with 13 columns:
```sql
CREATE TABLE IF NOT EXISTS public.rooms (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name TEXT NOT NULL,
    code TEXT NOT NULL UNIQUE,
    capacity INTEGER NOT NULL DEFAULT 60,
    room_type TEXT NOT NULL DEFAULT 'classroom',
    building TEXT,
    floor INTEGER,
    has_projector BOOLEAN DEFAULT FALSE,
    has_ac BOOLEAN DEFAULT FALSE,
    has_smart_board BOOLEAN DEFAULT FALSE,
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
```

### Limitations of Current Table
1. **No Department Affinity**: The table cannot represent departmental ownership (e.g., Computer Science owns `CL-101`–`CL-105`, Visual Media owns `VM-201`, Physical Sciences owns `SC-301`). Without `department_id`, the scheduling engine cannot prefer department-appropriate rooms (Soft Constraint 6).
2. **Coarse Room Categorization**: `room_type` is currently restricted to basic strings (`classroom`, `laboratory`, `seminar_hall`, `auditorium`), unable to distinguish non-teaching spaces (faculty rooms, department offices, store rooms).
3. **No Granular Equipment Spec**: Only three booleans exist (`has_projector`, `has_ac`, `has_smart_board`). Specialized hardware (GPU workstations, optical benches, fume hoods) cannot be queried by the constraint solver.
4. **Maintenance Availability**: Dynamic availability requires taking rooms offline for exams or maintenance without deactivating their historical records.

---

## 2. Proposed Additive Schema Enhancements

To satisfy Parts 3, 4, 7, and 8 of the Master Development Prompt while guaranteeing **zero data loss and zero breaking changes**, the following additive columns are proposed:

| Column Name | SQL Data Type | Nullable | Default | Constraints & Foreign Keys | Purpose |
| :--- | :--- | :---: | :---: | :--- | :--- |
| **`department_id`** | `UUID` | **YES** | `NULL` | `REFERENCES public.departments(id) ON DELETE SET NULL` | Department ownership; `NULL` for shared campus facilities (Amriteshwari Hall, Central Library) |
| **`room_category`** | `TEXT` | **YES** | `'General Classroom'` | `CHECK (room_category IN ('General Classroom', 'Computer Laboratory', 'Specialized Laboratory', 'Faculty Room', 'Department Office', 'Common Room', 'Store Room', 'Administrative Office', 'Other Facility'))` | 9-tier campus classification |
| **`is_lab`** | `BOOLEAN` | **NO** | `FALSE` | Indexed for fast lab queries | Fast filtering for laboratory subjects |
| **`is_available`** | `BOOLEAN` | **NO** | `TRUE` | Indexed | Operational status; `FALSE` during renovations/exams |
| **`facilities`** | `TEXT` | **YES** | `NULL` | Full-text searchable | Hardware specifications, workstations, software tools |
| **`equipment_spec`** | `JSONB` | **YES** | `'{}'` | JSONB | Structured hardware attributes (e.g. `{"computers": 40, "gpus": true}`) |
| **`floor_name`** | `TEXT` | **YES** | `NULL` | Descriptive | Human-readable label: "Ground Floor", "First Floor", etc. |
| **`verification_status`**| `TEXT` | **NO** | `'Requires Manual Verification'` | `CHECK (verification_status IN ('Verified', 'Requires Manual Verification', 'Unreadable', 'Possible Duplicate'))` | Audit tracking against physical blueprint photographs |

---

## 3. Backward Compatibility & System Integrity

1. **Primary Key Untouched**: `id UUID PRIMARY KEY DEFAULT gen_random_uuid()` remains intact.
2. **Foreign-Key Dependencies Preserved**: Existing foreign-key references from `timetable_entries.room_id` remain 100% valid.
3. **Frontend Compatibility**: `frontend/lib/api.ts` queries `rooms` via `select('*')`. Adding new nullable/defaulted columns will not break existing UI components, but enables rich floor-directory tabs and department filters.
4. **Backend API Compatibility**: `backend/app/api/v1/rooms.py` Pydantic models (`RoomCreate`, `RoomUpdate`) can seamlessly ingest the new optional fields.

---

## 4. Rollback Guarantee

If rollback is ever necessary, `ATT_ROOMS_MIGRATION_ROLLBACK.sql` safely drops only the 8 newly added columns and indexes without affecting original columns, existing rooms, or foreign keys.
