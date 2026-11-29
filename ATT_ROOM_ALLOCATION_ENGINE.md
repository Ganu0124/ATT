# ATT 2.0: Campus Room Allocation Engine
## Amrita Vishwa Vidyapeetham, Mysuru Campus
**Project Path:** `D:\ATT`  
**Phase:** 3 of 7 — Intelligent Timetable Generation Engine  
**Module:** `backend/app/services/timetable_engine/room_allocator.py`  

---

### 1. Real Campus Blueprint Integration

Amrita Vishwa Vidyapeetham, Mysuru Campus features **Block 1**, a 4-level academic and laboratory complex:

| Level | Physical Spaces & Verified Facilities | Designated Role in ATT 2.0 Engine |
|---|---|---|
| **Ground Floor (Floor 0)** | Computing Labs (`CL-101`, `CL-102`, `CL-103`, `CL-104`, `CL-105`), Science Labs (`SC-301`, `SC-302`), Server Room, Admin Offices | Dedicated Computer Science & Science practicals; centralized IT infrastructure |
| **First Floor (Floor 1)** | Classrooms `101`–`112`, Visual Media Lab (`VM-201`), Dept of Visual Communication | Classrooms for senior UG/PG; high-performance multimedia & animation suites |
| **Second Floor (Floor 2)** | Classrooms `201`–`212`, Faculty Chambers, Seminar Halls | Core Department of Computer Science lecture halls & seminar spaces |
| **Third Floor (Floor 3)** | Classrooms `301`–`312`, Auditorium, Project Laboratories | Large lecture sections, project review rooms, guest lectures |

---

### 2. Multi-Criteria Room Ranking Heuristic

The `RoomAllocator` evaluates candidate rooms using a multi-criteria scoring function:

$$\text{RoomScore}(r, s, subj) = 100.0 - \text{CapacityPenalty}(r, s) + \text{DeptBonus}(r, s) + \text{FloorBonus}(r) + \text{FacilityBonus}(r, subj)$$

1. **Room Type Gate**:
   - Laboratory subjects are strictly matched to `room_type = 'laboratory'`.
   - Theory subjects are matched to `room_type IN ('classroom', 'seminar_hall', 'auditorium')`.
2. **Capacity Headroom Optimization**:
   $$\text{WastedCapacity} = \text{Capacity}(r) - \text{Strength}(s)$$
   $$\text{CapacityPenalty} = \min(30.0, 0.5 \times \text{WastedCapacity})$$
   Avoids wasting 120-seat seminar halls on 30-student sections.
3. **Department Affinity Bonus (+20.0)**:
   Rewards assigning a section to classrooms in its parent department wing.
4. **Floor Continuity Bonus (+15.0)**:
   Keeps consecutive lectures on the same floor level, eliminating vertical stair congestion in Block 1.
5. **Specialized Equipment Match (+25.0)**:
   Matches required equipment (e.g. `computer_lab` or `multimedia`) to room facility tags.

---

### 3. Home Room Assignment Strategy

To minimize classroom hopping, `RoomAllocator.assign_home_rooms()` allocates each section a designated **Home Room**:
- At the start of the semester, each student cohort is paired with an optimal classroom matching its class size and department floor.
- Over 80% of theoretical lectures are held in this home room, giving students a fixed, predictable learning environment.
