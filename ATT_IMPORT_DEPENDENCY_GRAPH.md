# ATT 2.0: Import Dependency Graph & Topological Hierarchy
**Institution**: Amrita Vishwa Vidyapeetham, Mysuru Campus  
**Project**: Automatic Timetable Generator (ATT)  
**Deliverable**: Task 8 — Dependency Hierarchy  
**Status**: ARCHITECTED  

---

## 1. Topological Dependency Levels

To prevent foreign-key constraint violations during database imports, entities must be processed across **7 sequential topological tiers**:

```mermaid
graph TD
    subgraph Tier1 ["Tier 1: Master Roots (No Dependencies)"]
        DEP["departments (hod_id = null)"]
        SLOT["time_slots"]
        ROOM["rooms"]
        EGROUP["elective_groups"]
    end

    subgraph Tier2 ["Tier 2: Programs & Users"]
        PRG["programs"]
        PROF["profiles"]
    end

    subgraph Tier3 ["Tier 3: Faculty Credentials"]
        FDET["faculty_details"]
        FAVAIL["faculty_availability"]
        FLEAVE["faculty_leaves"]
    end

    subgraph Tier4 ["Tier 4: Curriculum & Cohorts"]
        SUB["subjects"]
        EGSUB["elective_group_subjects"]
        SEC["sections"]
        ENROLL["student_enrollments"]
    end

    subgraph Tier5 ["Tier 5: Teaching Allocations"]
        SUBASS["subject_assignments"]
    end

    subgraph Tier6 ["Tier 6: Scheduling Solutions"]
        TVERS["timetable_versions"]
        TENT["timetable_entries"]
    end

    subgraph Tier7 ["Tier 7: Operational Logs & Tracking"]
        ATT["attendance"]
        CONF["conflicts"]
        NOTIF["notifications"]
        AACT["admin_activity"]
        ALOG["audit_logs"]
    end

    DEP --> PRG
    DEP --> PROF
    DEP --> SUB
    PRG --> SEC
    PROF --> FDET
    PROF --> FAVAIL
    SLOT --> FAVAIL
    PROF --> FLEAVE
    PROF --> SEC
    PROF --> ENROLL
    SEC --> ENROLL
    EGROUP --> EGSUB
    SUB --> EGSUB
    SUB --> SUBASS
    PROF --> SUBASS
    SEC --> SUBASS
    PROF --> TVERS
    TVERS --> TENT
    SEC --> TENT
    SUBASS --> TENT
    ROOM --> TENT
    SLOT --> TENT
    TENT --> ATT
    PROF --> ATT
    TVERS --> CONF
    TENT --> CONF
    PROF --> NOTIF
    PROF --> AACT
    PROF --> ALOG
```

---

## 2. Circular Dependency Handling

$$\text{departments} \underset{\text{hod\_id}}{\longleftrightarrow} \text{profiles}$$

1. **Step 1**: Import `departments.csv` with `hod_id` set to `NULL`.
2. **Step 2**: Import `profiles.csv` referencing the populated `departments.id`.
3. **Step 3**: Execute deferred circular update:
   ```sql
   UPDATE public.departments d
   SET hod_id = p.id
   FROM public.profiles p
   WHERE p.department_id = d.id AND p.role IN ('admin', 'hod')
     AND d.hod_id IS NULL;
   ```
This eliminates mutual locking during table imports.
