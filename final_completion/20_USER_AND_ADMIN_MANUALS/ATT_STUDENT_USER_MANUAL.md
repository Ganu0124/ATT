# ATT 2.0: STUDENT USER MANUAL
**Project:** Automatic Timetable Generator 2.0 (ATT 2.0)  
**Institution:** Amrita Vishwa Vidyapeetham, Mysuru Campus  
**Target Audience:** Enrolled Students (BCA, MCA, B.Tech CSE, and other campus programs)  
**File Location:** `D:\ATT\handover\ATT_STUDENT_USER_MANUAL.md`  
**Revision:** 2.0.0 (Production Handover Edition)  
**Date:** November 2026  

---

## 1. Student Portal Access & Login

1. Open your web browser on your smartphone, tablet, or laptop.
2. Navigate to: `https://att.amrita.edu/login` (or campus student portal).
3. Enter your student institutional email address (e.g., `mys24bca001@my.amrita.edu`).
4. Enter your password and click **Sign In**.
5. The system verifies your student registration and directs you to the **Student Dashboard** (`/dashboard/student`).

---

## 2. Student Dashboard Overview (`/dashboard/student`)

The Student Dashboard is designed for clean, distraction-free viewing of your section's active academic schedule:
- **Active Section Badge:** Displays your registered Program, Semester, and Section (e.g., `BCA - Semester 1 - Section A`).
- **Today's Classes at a Glance:** Chronological list of today's lectures and laboratory practicals with start times and room numbers.
- **Current / Next Period Alert:** Dynamic banner showing the class currently in progress or the next upcoming lecture room.
- **Daily Break Indicators:** Highlights morning refreshment break (10:50–11:10) and lunch break (13:00–14:00).

---

## 3. Viewing Your Section Weekly Timetable

1. In the student dashboard, the primary view presents your **Weekly Class Grid** (Monday through Friday).
2. Each class card displays:
   - **Time Interval:** (e.g., `Period 1: 09:00 - 09:50`).
   - **Subject Name & Code:** (e.g., `21CSA101 - Problem Solving & C Programming`).
   - **Faculty Instructor:** Name and designation of the teacher.
   - **Classroom / Lab Number:** Physical location of the class (e.g., `Room A-101` or `Computer Lab 1`).
3. For multi-hour practical laboratory sessions (e.g., 2 consecutive hours post-lunch), the block spans across the connected periods seamlessly.

---

## 4. Classroom & Building Location Details

1. Tap or click on any classroom identifier (e.g., `Room B-204`).
2. A popup card provides orientation details:
   - **Building:** e.g., `Academic Block B`.
   - **Floor:** e.g., `2nd Floor, West Wing`.
   - **Room Type:** Lecture Hall or Computer Laboratory.

---

## 5. Downloading Your Timetable (PDF Export)

You can save an offline copy of your timetable for viewing without an active internet connection:
1. In the top-right corner of your schedule grid, click **Download Timetable (PDF)**.
2. A print-ready, formatted PDF schedule is generated for your section.
3. Save the PDF to your mobile phone or print it for your student binder.

---

## 6. Receiving Timetable Notifications & Alerts

1. The **Notification Bell** icon in the header displays alerts for:
   - **Official Schedule Release:** Announcements when the new semester timetable is formally published.
   - **Temporary Room Adjustments:** Real-time notices if a class is relocated (e.g., due to seminar hall use or audio-visual maintenance).
   - **Class Rescheduling:** Announcements regarding rescheduled instructional periods.
2. Ensure you check your notifications before the start of each academic day.

---

## 7. Privacy & Access Permissions (What Students Can Access)

In accordance with institutional data governance and privacy policies:
- **Authorized Student Access:**
  - Full read-only view of your enrolled section's weekly class schedule.
  - Classroom location and lecture hall facility information.
  - Course titles, course codes, and instructor designations.
  - Section-specific academic notices and room changes.
- **Restricted Administrative Data (NOT accessible to students):**
  - Students cannot edit, move, or modify any timetable assignments.
  - Students cannot view faculty personal leave records or availability matrices.
  - Students cannot access administrative management screens, room allocation engines, or audit logs.
  - Attempts to access administrative routes (`/dashboard/admin/*`) unconditionally trigger an HTTP 403 Forbidden redirect.
