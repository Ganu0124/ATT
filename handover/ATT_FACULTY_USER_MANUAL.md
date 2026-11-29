# ATT 2.0: FACULTY USER MANUAL
**Project:** Automatic Timetable Generator 2.0 (ATT 2.0)  
**Institution:** Amrita Vishwa Vidyapeetham, Mysuru Campus  
**Target Audience:** Teaching Faculty, Professors, Assistant Professors, Lab Instructors  
**File Location:** `D:\ATT\handover\ATT_FACULTY_USER_MANUAL.md`  
**Revision:** 2.0.0 (Production Handover Edition)  
**Date:** November 2026  

---

## 1. Faculty Portal Access & Login

1. Open your web browser and navigate to: `https://att.amrita.edu/login` (or campus intranet portal).
2. Enter your institutional email address (`@my.amrita.edu` or `@amrita.edu`).
3. Enter your password and click **Sign In**.
4. The system validates your faculty credentials and redirects you directly to your **Faculty Dashboard** (`/dashboard/faculty`).

---

## 2. The Faculty Dashboard Overview (`/dashboard/faculty`)

Your dashboard is personalized to your specific teaching assignments:
- **Weekly Teaching Load Meter:** Displays your total scheduled hours for the week against the institutional maximum cap (e.g., `14 / 18 Hours`).
- **Today's Schedule Card:** Immediate summary of today's classes with Time Slot, Subject Code, Section, and Classroom Number.
- **Next Upcoming Class Badge:** Highlights your very next lecture with a countdown timer.
- **Alert Center:** Displays timetable publication notices, classroom relocations, or substitute teaching requests.

---

## 3. Viewing Your Personal Weekly Timetable

1. On the Faculty Dashboard, the main pane displays your interactive **Weekly Teaching Grid** (Monday through Friday, Period 1 through Period 7).
2. Each scheduled class card displays:
   - **Time Interval:** (e.g., `09:00 - 09:50` or `14:00 - 15:40` for practical labs).
   - **Subject:** Subject Name and Course Code (e.g., `21CSA101 - Data Structures`).
   - **Section:** (e.g., `BCA Semester 1 - Section A`).
   - **Classroom / Lab:** (e.g., `Room A-101` or `Comp Lab 2`).
3. Hovering over any card displays full course details, syllabus credit units, and enrolled student count.

---

## 4. Classroom Navigation & Equipment Verification

1. Click on the classroom link (e.g., `Room A-101`) on any session card.
2. A drawer opens displaying room details:
   - **Building & Floor:** e.g., `Main Academic Block, 1st Floor`.
   - **Seating Capacity:** e.g., `60 Seats`.
   - **Installed Facilities:** Projector, Audio Mic, Smart Screen, Air Conditioning.
3. For laboratory sessions, verify that the designated lab matches your practical software requirements (e.g., Python 3.12, GCC, or database servers).

---

## 5. Managing Teaching Availability Preferences

*(Note: Requires Administrator Approval to take effect).*

If you have recurring administrative obligations (e.g., Doctoral committee meetings, research lab hours):
1. Navigate to **My Preferences** > **Availability**.
2. Click on the time grid to mark slots as **Preferred**, **Neutral**, or **Unavailable**.
3. Click **Submit Availability Preferences**.
4. **Important Notice:** Availability submissions are routed to your Head of Department and Timetable Administrator. The engine incorporates these constraints during the next timetable synthesis cycle.

---

## 6. Applying for Leave (`/dashboard/leaves`)

*(Note: Applying for leave requires formal HOD approval).*

To request academic or casual leave during instructional days:
1. Navigate to **Leaves** (`/dashboard/leaves`) in the sidebar.
2. Click **Apply for Leave**.
3. Select Leave Type: `Casual Leave`, `Duty Leave (Conference/FDP)`, `Medical Leave`.
4. Select Start Date and End Date.
5. In the **Schedule Adjustment Plan** field, indicate whether you have arranged substitute coverage with a colleague.
6. Click **Submit Leave Request**.
7. Once approved by the HOD, the timetable engine automatically flags your affected sessions for temporary reassignment or rescheduling.

---

## 7. Viewing Schedule Notifications (`/dashboard/notifications`)

1. Click the **Bell Icon** in the top navigation bar or navigate to `/dashboard/notifications`.
2. Real-time alerts include:
   - New Timetable Version Published.
   - Emergency Classroom Relocation (e.g., projector maintenance in Room A-101; moved to Room B-204).
   - Holiday / Examination Schedule Overrides.
3. Click **Mark as Read** to clear alerts.

---

## 8. Reporting Timetable Conflicts

If you discover an error or personal conflict in your published schedule:
1. Open the specific session card on your timetable grid.
2. Click **Report Issue**.
3. Select Conflict Reason:
   - `Personal Overlap` (Conflicting academic or administrative commitment).
   - `Room Inadequacy` (Classroom too small for student attendance).
   - `Consecutive Teaching Load Exceeded` (Teaching > 3 hours continuously without break).
4. Enter explanatory details and click **Send to Coordinator**.
5. Your Timetable Administrator receives the flagged issue on the Conflict Management screen.

---

## 9. Downloading and Printing Your Timetable

1. Navigate to the top-right corner of your timetable grid.
2. Click **Export**:
   - **Download PDF:** Generates an A4 portrait printable schedule with Amrita University letterhead.
   - **Add to Google / Outlook Calendar (.ics):** Downloads an iCalendar file allowing you to sync all semester lectures directly to your smartphone or laptop calendar.
