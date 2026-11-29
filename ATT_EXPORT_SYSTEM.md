# ATT 2.0: CLIENT-SIDE EXPORT SYSTEM SPECIFICATION
## Amrita Vishwa Vidyapeetham, Mysuru Campus

### 1. Overview & Architectural Goals
The ATT 2.0 Export System (`frontend/lib/export.ts`) delivers client-side vector PDF and multi-column Excel generation without relying on backend rendering engines or external cloud conversion services.

---

### 2. Technologies Used
- **`jspdf` (v4.2.1):** High-precision vector graphics, custom fonts, geometry layout, and landscape multi-cell tables.
- **`xlsx` (v0.18.5):** Binary workbook construction, auto-sized columns, and multi-sheet support.

---

### 3. Export Capabilities

#### 1. Landscape Academic Timetable PDF (`exportTimetableToPDF`)
- **Page Geometry:** A4 Landscape (`297mm × 210mm`), 14mm margins.
- **Header:** Amrita Vishwa Vidyapeetham Mysuru Campus official banner, department name, academic year, version label.
- **Schedule Metadata Card:** Displays Section / Faculty / Room name, total periods scheduled, generation timestamp.
- **10-Column Academic Matrix:**
  - 8 Instructional periods (P1 to P8) with start and end times.
  - Dedicated column for 10-minute Morning Tea Break.
  - Dedicated column for 50-minute Lunch Break.
- **Cell Styling:**
  - Theory Lectures: Soft Indigo surface with subject code, title, faculty, and room.
  - 2-Hour Practical Labs: Soft Emerald surface with `🧪 LAB` badge.
  - Break periods: Amber highlighted vertical dividers.
- **Footer:** Formal compliance verification statement.

#### 2. Master Timetable Excel Workbook (`exportTimetableToExcel`)
- Auto-sized columns: Day, Time Slot, Start Time, End Time, Subject Code, Subject Name, Faculty Member, Room / Lab, Building / Floor, Section, Session Type, Lab Duration, Locked Status.

#### 3. Faculty Workload Excel (`exportWorkloadToExcel`)
- Columns: Faculty Name, Department, Designation, Assigned Hours, Max Weekly Hours, Utilization (%), Status (Optimal / Light / Overload).

#### 4. Room Utilization Excel (`exportRoomUtilizationToExcel`)
- Columns: Room Name, Room Type, Capacity, Sessions / Week, Utilization (%), Building, Floor.
