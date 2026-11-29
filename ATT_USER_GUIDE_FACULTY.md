# ATT 2.0: USER GUIDE — FACULTY
## Personal Teaching Schedule, Workload Tracker & Leave Management Manual
### Institution: Amrita Vishwa Vidyapeetham, Mysuru Campus
**Workspace:** `D:\ATT`  
**Target Role:** `faculty`  
**Primary URL:** `https://att.amrita.edu/dashboard/faculty` (Local: `http://localhost:3000/dashboard/faculty`)  
**Date:** November 29, 2026

---

## 1. Overview & Authorized Responsibilities

The **Faculty** role is provided to Professors, Associate Professors, Assistant Professors, and Laboratory Instructors. Faculty members can view their personalized daily and weekly teaching schedules, track their weekly contact hours, locate assigned classrooms and laboratories, review designated break periods, log time preferences, and submit leave applications.

---

## 2. Login Procedure

1. Open your browser and navigate to `https://att.amrita.edu/login`.
2. Enter your university faculty email address (e.g. `rohan.iyer@my.amrita.edu` or `faculty@amrita.edu`).
3. Enter your password and click **Sign In**.
4. You will be redirected to the Faculty Portal at `/dashboard/faculty`.

---

## 3. Dashboard Overview & Key Controls

The Faculty Portal features three primary sections:

### A. Today's Teaching Schedule (Quick Glance)
- Displays lectures and laboratories scheduled for the current calendar day.
- Shows time slot, period number, subject code & title, section, and room number (e.g. `LH-101` or `Computer Lab 2`).

### B. Weekly Schedule Grid
- Visual matrix spanning Monday through Saturday.
- Color-coded cells differentiate **Theory Lectures** (Blue) from **Continuous Laboratory Practicals** (Purple).
- Highlights campus break periods:
  - **Morning Tea Break:** 10:50 - 11:00 (Always free).
  - **Lunch Break:** 13:00 - 13:50 (Always free).
  - **Saturday Afternoon:** Free after 13:00.

### C. Weekly Workload Gauge
- Displays total assigned contact hours (e.g. `14 / 18 Hours`).
- Green progress bar confirms your schedule is compliant with university regulations.

---

## 4. Step-by-Step Operational Instructions

### Task 1: Viewing Your Weekly Schedule
1. In the sidebar, select **My Timetable** (`/dashboard/faculty`).
2. The weekly grid renders all scheduled teaching periods.
3. Click on any session card to view detailed class information:
   - Enrolled student strength.
   - Assigned classroom building and floor (e.g. *Block 1, Floor 2, Room LH-204*).
   - Equipment provided (Projector, Smart Board, Audio).

### Task 2: Submitting a Faculty Leave Request
1. From the navigation sidebar, select **Leave Management** (`/dashboard/leaves`).
2. Click the blue **Apply for Leave** button.
3. In the modal form:
   - **Leave Type:** Select *Casual Leave*, *Academic Duty (Conference/Workshop)*, or *Medical Leave*.
   - **Start Date & End Date:** Choose the dates when you will be away.
   - **Reason:** Enter brief notes for the HOD.
4. Click **Submit Request**.
5. Once approved by your HOD, the timetable engine automatically flags those calendar slots as unavailable, preventing scheduling collisions during auto-repair or term adjustments.

### Task 3: Exporting Your Personal Teaching Schedule
1. On your timetable screen, click the **Export** button in the top action bar.
2. Select **Download PDF** for an official A4 document ready for printing or office posting.
3. Select **Export Excel (.xlsx)** for personal calendar planning.

---

## 5. Common Errors & Troubleshooting

| Error Symptom | Probable Cause | Recommended Solution |
|---|---|---|
| **"No timetable sessions visible"** | The master timetable is still in `draft` or `under_review` status. | Contact your department HOD; faculty schedules appear automatically upon official publication. |
| **"Assigned hours exceed 18 hours"** | Curriculum subject assignment overage. | Notify your HOD immediately; the committee will reallocate hours to an assistant instructor. |
| **"Leave dates blocked"** | Selected dates conflict with declared university examination windows. | Check the academic calendar (`/dashboard/calendar`) for institutional blackout dates. |

---

## 6. Logout Procedure

Click on your profile avatar in the upper right header and select **Sign Out**.
