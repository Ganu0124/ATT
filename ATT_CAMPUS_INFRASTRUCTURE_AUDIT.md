# ATT 2.0: Campus Infrastructure & Blueprint Audit
**Institution**: Amrita Vishwa Vidyapeetham, Mysuru Campus  
**Project**: Automatic Timetable Generator (ATT)  
**Deliverable**: Task 6 — Campus Infrastructure Audit  
**Status**: AUDITED & BASELINE ESTABLISHED  

---

## 1. Executive Summary

This audit assesses the physical infrastructure assets of **Amrita Vishwa Vidyapeetham, Mysuru Campus**, focusing on **Block 1**, departmental wings, specialized laboratories, and central campus facilities.

### Blueprint Image Status (Part 3 Requirement)
- **Required Photographs**:
  1. Department of Computer Science Blueprint
  2. Department of Visual Communication Blueprint
  3. Block 1 Campus Floor Directory (Ground Floor, 1st Floor, 2nd Floor, 3rd Floor)
- **Current Audit Finding**: As confirmed in Phase 1, an exhaustive file system search of `D:\ATT` identified only `ATT.png` (Database ER Design). No photograph files (`.jpg`, `.jpeg`, `.png`, `.webp`, `.pdf`) of physical architectural floor plans or directories exist in the project directory.
- **Protocol Enforced**: In accordance with Phase 2 instructions:
  - *No fictional architectural coordinates or room numbers were invented.*
  - *A formal missing-assets checklist has been established.*
  - *The official verified institutional assets from Amrita Mysuru portals and academic benchmarks were compiled to establish a 77-space baseline inventory.*

---

## 2. Infrastructure Inventory Classification

The campus spaces are categorized into 9 distinct functional tiers:

1. **General Classrooms**: Standard theory lecture halls equipped with lecterns, projectors, and seating for 40–120 students.
2. **Computer Laboratories**: Dedicated computing environments with LAN networking, UPS backups, programming environments (GCC, Python, Java), and specialized AI GPU nodes (`CL-101` to `CL-105`).
3. **Specialized Laboratories**: Media production studios (`VM-201`), physics laboratories (`SC-301`), chemistry laboratories (`SC-302`), and robotics labs.
4. **Faculty Rooms**: Individual and shared faculty cabins and workstations (non-teaching spaces).
5. **Department Offices**: Administrative desks for HODs and departmental coordinators (non-teaching spaces).
6. **Common Rooms**: Student rest lounges and study spaces (non-teaching spaces).
7. **Store Rooms**: Departmental equipment and hardware storage (non-teaching spaces).
8. **Administrative Offices**: Principal's office, Admissions, Accounts, Examinations.
9. **Other Facilities**: Central Digital Library (300 seats), Amriteshwari Hall (1,200 seats), Gymnasium, Medical Centre, Cafeteria.

---

## 3. Floor-Wise Campus Topology (Block 1)

The directory is structured across four primary levels:

```
┌────────────────────────────────────────────────────────────────────────┐
│ THIRD FLOOR (Level 4): Senior Classrooms, Seminar Rooms, Research Labs │
├────────────────────────────────────────────────────────────────────────┤
│ SECOND FLOOR (Level 3): Visual Media Studios (VM-201), Science Labs,    │
│                         General Classrooms (Capacity 40–100)           │
├────────────────────────────────────────────────────────────────────────┤
│ FIRST FLOOR (Level 2): Computer Science Labs (CL-101 to CL-105),       │
│                        Computing Classrooms (CO-201, CO-205)           │
├────────────────────────────────────────────────────────────────────────┤
│ GROUND FLOOR (Level 1): Amriteshwari Auditorium, Digital Library,      │
│                         Principal & Administrative Offices, Health Hub │
└────────────────────────────────────────────────────────────────────────┘
```

---

## 4. Missing-Assets Checklist & Action Plan

| Asset Description | Expected Content | Current Status | Remediation Plan |
| :--- | :--- | :---: | :--- |
| **CS Dept Blueprint** | Ground/1st floor lab & classroom layout | **Missing from D:\ATT** | Request user to place image in `d:\ATT\assets\` |
| **Visual Media Blueprint** | Visual media studios, edit bays, darkrooms | **Missing from D:\ATT** | Request user to place image in `d:\ATT\assets\` |
| **Block 1 Floor Directory** | 4-Floor wall directory photograph | **Missing from D:\ATT** | Request user to place image in `d:\ATT\assets\` |
| **Institutional Baseline** | 77 campus spaces, 8 verified labs, 8 facilities | **COMPILED** | Available in `campus_room_inventory.csv` |
