const fs = require('fs');
const path = require('path');
const XLSX = require(path.resolve(__dirname, '../frontend/node_modules/xlsx'));

const targetDir = path.resolve('D:/ATT/final_execution');
if (!fs.existsSync(targetDir)) {
  fs.mkdirSync(targetDir, { recursive: true });
}

console.log('Generating CSE_PILOT_HUMAN_UAT.xlsx...');

const wb = XLSX.utils.book_new();

// Sheet 1: Overview
const overviewData = [
  ['AMRITA VISHWA VIDYAPEETHAM - MYSURU CAMPUS'],
  ['AUTOMATIC TIMETABLE GENERATOR 2.0 (ATT 2.0) - CSE PILOT HUMAN UAT WORKBOOK'],
  ['Document ID:', 'ATT-UAT-CSE-2026-001'],
  ['Evaluation Phase:', 'Supervised CSE Departmental Pilot'],
  ['Target Environment:', 'Campus Intranet Staging (http://localhost:3000 / Campus Server)'],
  ['Target Department:', 'Department of Computer Science (DEP_CS)'],
  ['Execution Date:', 'December 2026 (Scheduled)'],
  [],
  ['ROLE-WISE TEST CASE DISTRIBUTION & READINESS TARGETS'],
  ['Role', 'Test Code Range', 'Total Test Cases', 'Critical Tests', 'Target Success Rate', 'Status'],
  ['Super Admin', 'UAT-SA-01 to UAT-SA-03', 3, 3, '100% Critical Pass', 'PENDING HUMAN EXECUTION'],
  ['System Administrator', 'UAT-ADM-01 to UAT-ADM-05', 5, 4, '100% Critical Pass', 'PENDING HUMAN EXECUTION'],
  ['Head of Department (HOD)', 'UAT-HOD-01 to UAT-HOD-05', 5, 4, '100% Critical Pass', 'PENDING HUMAN EXECUTION'],
  ['Teaching Faculty', 'UAT-FAC-01 to UAT-FAC-04', 4, 3, '100% Critical Pass', 'PENDING HUMAN EXECUTION'],
  ['Student', 'UAT-STU-01 to UAT-STU-03', 3, 2, '100% Critical Pass', 'PENDING HUMAN EXECUTION'],
  ['TOTAL', '', 20, 16, '100% Critical / >=95% Overall', 'PENDING HUMAN EXECUTION'],
  [],
  ['MANDATORY HUMAN UAT EXECUTION INSTRUCTIONS:'],
  ['1. ZERO FABRICATED EVIDENCE: Do not mark tests as passed without physical verification on live devices.'],
  ['2. STATUS INITIALIZATION: All actual results and statuses are initialized to PENDING.'],
  ['3. TEST ROLES: Each test must be performed by an authorized campus individual with appropriate role permissions.'],
  ['4. DEFECT LOGGING: Any deviation must be recorded in the Notes column with step reproduction details.'],
  ['5. INSTITUTIONAL SIGN-OFF: Each sheet must receive a physical signature upon completion.'],
  [],
  ['INSTITUTIONAL UAT SIGN-OFF RECORD'],
  ['Role', 'Evaluator Name', 'Designation', 'Evaluation Date', 'Final Decision (GO / NO-GO)', 'Signature'],
  ['Super Admin', '', 'Associate Dean / ICT Director', '', 'PENDING', ''],
  ['System Administrator', '', 'Lead Systems Administrator', '', 'PENDING', ''],
  ['HOD (Computer Science)', '', 'Head, Department of CS', '', 'PENDING', ''],
  ['Faculty Representative', '', 'Assistant Professor (Senior Grade)', '', 'PENDING', ''],
  ['Student Representative', '', 'Student Council Academic Lead', '', 'PENDING', '']
];
const wsOverview = XLSX.utils.aoa_to_sheet(overviewData);
XLSX.utils.book_append_sheet(wb, wsOverview, 'Overview & Sign-off');

// Helper to create test sheets
function addTestSheet(wb, sheetName, testRows) {
  const headers = [
    'Test ID', 'Role', 'Feature Area', 'Criticality', 'Preconditions', 'Step-by-Step Instructions',
    'Expected Result', 'Actual Result', 'Pass/Fail Status', 'Evidence / Screenshot Reference', 'Tester Name', 'Date Completed'
  ];
  const sheetData = [headers, ...testRows];
  const ws = XLSX.utils.aoa_to_sheet(sheetData);
  XLSX.utils.book_append_sheet(wb, ws, sheetName);
}

// 1. Super Admin Tests (3 tests)
const saTests = [
  [
    'UAT-SA-01', 'Super Admin', 'Authentication & Role Delegation', 'CRITICAL',
    'Application is running. Super Admin credentials available.',
    '1. Navigate to /login.\n2. Enter Super Admin credentials.\n3. Open /admin/users.\n4. Change a test user role from Faculty to HOD.\n5. Verify audit log entry.',
    'Role is updated in database and reflected immediately. Audit log captures the action.',
    '', 'PENDING', '', '', ''
  ],
  [
    'UAT-SA-02', 'Super Admin', 'Institutional Academic Year Setup', 'CRITICAL',
    'Logged in as Super Admin.',
    '1. Navigate to /admin/academic-years.\n2. Configure Academic Year 2026-2027.\n3. Define working days (Monday-Friday) and teaching slots (7 slots + 2 breaks).\n4. Save settings.',
    'Configuration persists in database. New timetable runs enforce the updated calendar boundaries.',
    '', 'PENDING', '', '', ''
  ],
  [
    'UAT-SA-03', 'Super Admin', 'Database Disaster Recovery Verification', 'CRITICAL',
    'PowerShell access on server. Backup script configured.',
    '1. Trigger automated backup via ATT_POSTGRES_BACKUP.ps1.\n2. Verify generated snapshot and SHA256 hash.\n3. Execute restore drill via ATT_POSTGRES_RESTORE.ps1.\n4. Confirm 100% row integrity check.',
    'Backup and restore execute without errors. SHA256 checksum validates bit-perfect restoration.',
    '', 'PENDING', '', '', ''
  ]
];
addTestSheet(wb, 'Super Admin', saTests);

// 2. System Administrator Tests (5 tests)
const admTests = [
  [
    'UAT-ADM-01', 'System Administrator', 'Curriculum & Subject Ingestion', 'CRITICAL',
    'Logged in as System Administrator.',
    '1. Open /admin/subjects.\n2. Upload or import CSE Semester 1 curriculum CSV.\n3. Verify Theory vs Lab hour breakdown and credit validation.\n4. Check prerequisite linking.',
    'All subjects are parsed with 0 errors. Lecture, tutorial, and practical splits match syllabus.',
    '', 'PENDING', '', '', ''
  ],
  [
    'UAT-ADM-02', 'System Administrator', 'Room Inventory & Facility Mapping', 'CRITICAL',
    'Logged in as System Administrator.',
    '1. Open /admin/rooms.\n2. Verify 15 campus spaces (Classrooms, Labs, Seminar Hall, Auditorium).\n3. Update capacity and equipment tags (Projector, High-performance PCs).\n4. Save changes.',
    'Room records update successfully. Capacity constraints are updated in solver cache.',
    '', 'PENDING', '', '', ''
  ],
  [
    'UAT-ADM-03', 'System Administrator', 'Faculty Profile & Workload Limits', 'CRITICAL',
    'Logged in as System Administrator.',
    '1. Open /admin/faculty.\n2. Verify 22 CSE faculty records.\n3. Ensure weekly teaching workload cap is set between 16 and 22 hours.\n4. Save changes.',
    'Faculty profiles reflect correct designation, qualification, and workload limits.',
    '', 'PENDING', '', '', ''
  ],
  [
    'UAT-ADM-04', 'System Administrator', 'System Health & Metrics Monitoring', 'MEDIUM',
    'Application running under pilot workload.',
    '1. Query API health endpoint /health.\n2. Check latency and response status.\n3. Verify backend server resource utilization (CPU, memory).\n4. Check error log output.',
    'Health endpoint returns healthy status in <50ms. CPU utilization remains under 40%.',
    '', 'PENDING', '', '', ''
  ],
  [
    'UAT-ADM-05', 'System Administrator', 'Automated Daily Backup Schedule', 'CRITICAL',
    'Windows Task Scheduler or system cron configured.',
    '1. Verify task ATT_Daily_Database_Backup in Task Scheduler.\n2. Inspect backup directory D:\\ATT\\backups.\n3. Verify rotation deletes backups older than 30 days.',
    'Backup task triggers reliably at 02:00 AM daily. Archive retention maintains last 30 snapshots.',
    '', 'PENDING', '', '', ''
  ]
];
addTestSheet(wb, 'System Administrator', admTests);

// 3. Head of Department Tests (5 tests)
const hodTests = [
  [
    'UAT-HOD-01', 'HOD', 'Automated Timetable Generation Run', 'CRITICAL',
    'Logged in as CSE HOD (Dr. Manohar N.).',
    '1. Navigate to /hod/generate.\n2. Select Academic Year 2026-2027, Semester 1.\n3. Click "Generate Timetable" with seed=42.\n4. Observe progress bar and elapsed execution time.',
    'Engine completes generation in <5 seconds. 100% of 71 sessions placed with 0 hard conflicts.',
    '', 'PENDING', '', '', ''
  ],
  [
    'UAT-HOD-02', 'HOD', 'Hard Constraint Zero-Conflict Audit', 'CRITICAL',
    'Timetable generated in UAT-HOD-01.',
    '1. Open /hod/audit.\n2. Review validation report for all 20 hard constraints (H1-H20).\n3. Verify zero faculty overlap, zero room collisions, and zero section double-bookings.',
    'Validation report confirms Is Valid = True and Hard Violations = 0.',
    '', 'PENDING', '', '', ''
  ],
  [
    'UAT-HOD-03', 'HOD', 'Interactive Drag-and-Drop Slot Move & Conflict Alert', 'CRITICAL',
    'Timetable displayed on interactive grid.',
    '1. Drag a theory lecture into a slot where the faculty is already teaching another section.\n2. Observe conflict alert popup.\n3. Drag to a valid conflict-free slot.\n4. Confirm placement.',
    'System immediately flags H1 Faculty Double Booking and blocks invalid drop. Valid drop succeeds.',
    '', 'PENDING', '', '', ''
  ],
  [
    'UAT-HOD-04', 'HOD', 'Session Locking & Partial Regeneration', 'MEDIUM',
    'Timetable view open.',
    '1. Lock 3 specific faculty lecture slots.\n2. Click "Re-optimize Soft Constraints".\n3. Verify locked slots remain in exact specified coordinates while other sessions adjust.',
    'Locked sessions remain completely unchanged. Soft fitness improves on surrounding sessions.',
    '', 'PENDING', '', '', ''
  ],
  [
    'UAT-HOD-05', 'HOD', 'Departmental Timetable Publication & Export', 'CRITICAL',
    'Timetable approved by HOD.',
    '1. Click "Publish Timetable to Campus".\n2. Export PDF version for notice boards.\n3. Export Excel version for departmental records.\n4. Verify cell data parity.',
    'Status changes to PUBLISHED. PDF and Excel files generate cleanly with 100% data fidelity.',
    '', 'PENDING', '', '', ''
  ]
];
addTestSheet(wb, 'HOD', hodTests);

// 4. Teaching Faculty Tests (4 tests)
const facTests = [
  [
    'UAT-FAC-01', 'Faculty', 'Faculty Dashboard & Personalized Schedule View', 'CRITICAL',
    'Logged in as CSE Faculty member.',
    '1. Navigate to /faculty/dashboard.\n2. View weekly timetable schedule.\n3. Verify all assigned subjects, sections, and room numbers match teaching allocation.',
    'Personal schedule displays correctly. Zero overlapping lectures or phantom assignments.',
    '', 'PENDING', '', '', ''
  ],
  [
    'UAT-FAC-02', 'Faculty', 'Availability & Leave Submission', 'CRITICAL',
    'Logged in as Faculty member.',
    '1. Open /faculty/availability.\n2. Mark Wednesday Slot 1 (08:30-09:30) as "Unavailable - Research Duty".\n3. Submit leave request for a specific upcoming date.\n4. Verify request submission.',
    'Availability grid updates in database. HOD portal reflects faculty unavailable window.',
    '', 'PENDING', '', '', ''
  ],
  [
    'UAT-FAC-03', 'Faculty', 'Continuous Lab Block Verification', 'CRITICAL',
    'Faculty assigned to a programming laboratory.',
    '1. Inspect scheduled laboratory session on grid.\n2. Verify laboratory occupies 2 continuous unbroken slots.\n3. Confirm laboratory is located in a designated Computer Lab with PCs.',
    'Lab is scheduled across contiguous slots (e.g. 14:00-16:00) with no intervening lecture or break.',
    '', 'PENDING', '', '', ''
  ],
  [
    'UAT-FAC-04', 'Faculty', 'Mobile & Tablet Responsive Inspection', 'MEDIUM',
    'Accessing from mobile browser or resized viewport (<768px).',
    '1. Open faculty timetable on mobile device.\n2. Test day toggle and period card rendering.\n3. Verify touch scrolling and readability.',
    'Timetable adapts to single-day cards. Navigation remains clear and readable without clipping.',
    '', 'PENDING', '', '', ''
  ]
];
addTestSheet(wb, 'Teaching Faculty', facTests);

// 5. Student Tests (3 tests)
const stuTests = [
  [
    'UAT-STU-01', 'Student', 'Student Cohort Timetable View', 'CRITICAL',
    'Logged in as CSE Student (BCA Sem 1).',
    '1. Navigate to /student/timetable.\n2. Verify daily schedule for enrolled section.\n3. Check subject names, instructor names, and classroom locations.',
    'Section schedule loads with correct rooms, subject codes, and instructor names.',
    '', 'PENDING', '', '', ''
  ],
  [
    'UAT-STU-02', 'Student', 'Break & Lunch Period Integrity', 'CRITICAL',
    'Student viewing weekly schedule.',
    '1. Inspect 10:30-11:00 morning break window.\n2. Inspect 13:00-14:00 institutional lunch break window.\n3. Confirm zero academic classes are scheduled during these windows.',
    'Break periods are completely clear of scheduled classes across all 5 weekdays.',
    '', 'PENDING', '', '', ''
  ],
  [
    'UAT-STU-03', 'Student', 'Daily Timetable Export (PDF / iCal)', 'MEDIUM',
    'Student on timetable page.',
    '1. Click "Export PDF Schedule".\n2. Download file and inspect formatting.\n3. Click "Subscribe to Calendar (iCal)".\n4. Verify calendar file import into Google Calendar / Outlook.',
    'PDF downloads with clean grid formatting. iCal file imports smoothly into student calendar.',
    '', 'PENDING', '', '', ''
  ]
];
addTestSheet(wb, 'Student', stuTests);

// Write workbook
const outPath = path.join(targetDir, 'CSE_PILOT_HUMAN_UAT.xlsx');
XLSX.writeFile(wb, outPath);
console.log(`Successfully generated ${outPath}`);
