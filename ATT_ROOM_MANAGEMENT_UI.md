# ATT 2.0: CAMPUS INFRASTRUCTURE & ROOM MANAGEMENT UI SPECIFICATION
## Amrita Vishwa Vidyapeetham, Mysuru Campus

### 1. Overview
The Campus Infrastructure & Room Management interface (`frontend/app/dashboard/admin/rooms/page.tsx`) maintains the physical inventory of classrooms, laboratories, seminar halls, and auditoriums across campus blocks and floors.

---

### 2. The 3-Tier Campus Space Inventory

During Phase 2 campus audits and Phase 3/4 engine verifications, the room inventory was established in 3 tiers:

| Inventory Tier | Space Count | Description | Primary Use Case |
|---|:---:|---|---|
| **`VERIFIED`** | **56 Spaces** | Ground-truth physical spaces physically audited at Amrita Vishwa Vidyapeetham, Mysuru Campus. | Official Production Timetable Scheduling |
| **`BENCHMARK`** | **77 Spaces** | Full campus capacity including specialized departmental computing centers and research labs. | Academic Peak Capacity & Departmental Load Benchmarks |
| **`SYNTHETIC`** | **87 Spaces** | Extended capacity modeled for multi-program expansion and stress testing. | Scalability Benchmarking & Future Academic Expansions |

---

### 3. Space Types & Equipment Attributes
- **`classroom`:** Standard instructional lecture hall (capacities 50–70 seats).
- **`laboratory`:** Computing center, electronics lab, or physics/chemistry laboratory (capacities 30–65 workstations).
- **`seminar_hall`:** Tiered presentation hall with AV facilities (capacities 100–180 seats).
- **`auditorium`:** Campus main auditorium for joint lectures and guest addresses (capacity 500+ seats).

**Equipment Tags:**
- Air Conditioned (`has_ac`)
- Digital Projector (`has_projector`)
- Smart Board (`has_smart_board`)
- Workstations / Computer Terminals
