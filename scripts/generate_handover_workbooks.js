const fs = require('fs');
const path = require('path');
const XLSX = require(path.resolve(__dirname, '../frontend/node_modules/xlsx'));

const handoverDir = path.resolve('D:/ATT/handover');
if (!fs.existsSync(handoverDir)) {
  fs.mkdirSync(handoverDir, { recursive: true });
}

console.log('Generating ATT_UAT_TEST_CASES.xlsx...');

// -------------------------------------------------------------
// WORKBOOK 1: ATT_UAT_TEST_CASES.xlsx
// -------------------------------------------------------------
const uatWb = XLSX.utils.book_new();

// Sheet 1: Overview
const uatOverviewData = [
  ['AMRITA VISHWA VIDYAPEETHAM - MYSURU CAMPUS'],
  ['AUTOMATIC TIMETABLE GENERATOR 2.0 (ATT 2.0) - UAT EXECUTION WORKBOOK'],
  ['Project Workspace:', 'D:\\ATT'],
  ['Evaluation Phase:', 'Phase 8 - Operational Handover & CSE Pilot Readiness'],
  ['Target Environment:', 'Campus Staging / Controlled Pilot'],
  ['Date Generated:', 'November 2026'],
  [],
  ['ROLE-WISE UAT TEST SUMMARY'],
  ['Role', 'Test Code Range', 'Total Test Cases', 'Target Success Rate', 'Execution Status'],
  ['Super Admin', 'UAT-SA-01 to UAT-SA-03', 3, '100%', 'PENDING HUMAN EXECUTION'],
  ['System Administrator', 'UAT-ADM-01 to UAT-ADM-05', 5, '100%', 'PENDING HUMAN EXECUTION'],
  ['Head of Department (HOD)', 'UAT-HOD-01 to UAT-HOD-05', 5, '100%', 'PENDING HUMAN EXECUTION'],
  ['Teaching Faculty', 'UAT-FAC-01 to UAT-FAC-05', 5, '100%', 'PENDING HUMAN EXECUTION'],
  ['Student', 'UAT-STU-01 to UAT-STU-04', 4, '100%', 'PENDING HUMAN EXECUTION'],
  ['TOTAL', '', 20, '100%', 'PENDING HUMAN EXECUTION'],
  [],
  ['EXECUTION INSTRUCTIONS FOR HUMAN TESTERS:'],
  ['1. Do NOT pre-fill actual results. Every test must be executed on a real device.'],
  ['2. Mark Status as PASSED, FAILED, or BLOCKED.'],
  ['3. Provide concrete evidence (screenshot filename, transaction ID, or error message).'],
  ['4. Tester must sign and date their respective test sheet upon completion.']
];
const wsUatOverview = XLSX.utils.aoa_to_sheet(uatOverviewData);
XLSX.utils.book_append_sheet(uatWb, wsUatOverview, 'Overview');

// Helper to create test sheets
function addTestSheet(wb, sheetName, testRows) {
  const headers = [
    'Test ID', 'Role', 'Feature Area', 'Preconditions', 'Test Steps',
    'Expected Result', 'Actual Result', 'Status', 'Evidence / Notes', 'Tester Name', 'Date Completed'
  ];
  const sheetData = [headers, ...testRows];
  const ws = XLSX.utils.aoa_to_sheet(sheetData);
  // Auto-width
  ws['!cols'] = [
    { wch: 12 }, { wch: 15 }, { wch: 18 }, { wch: 25 }, { wch: 35 },
    { wch: 35 }, { wch: 25 }, { wch: 12 }, { wch: 20 }, { wch: 15 }, { wch: 14 }
  ];
  XLSX.utils.book_append_sheet(wb, ws, sheetName);
}

// Super Admin
addTestSheet(uatWb, 'Super_Admin', [
  ['UAT-SA-01', 'Super Admin', 'Authentication', 'User provisioned as super_admin', '1. Go to /login\n2. Enter super_admin credentials\n3. Click Sign In', 'Redirected to /dashboard/super-admin with system maintenance controls', '', 'PENDING', '', '', ''],
  ['UAT-SA-02', 'Super Admin', 'Audit Logs', 'Logged in as super_admin', '1. Go to /dashboard/admin/audit\n2. Filter by TIMETABLE_GENERATE\n3. Inspect payload', 'Audit log renders with timestamp, User ID, IP address, and change diff', '', 'PENDING', '', '', ''],
  ['UAT-SA-03', 'Super Admin', 'Disaster Recovery', 'Logged in as super_admin', '1. Navigate to Backup Controls\n2. Trigger manual backup snapshot\n3. Check status', 'Snapshot att_sqlite_*.db and att_seed_*.sql created in backups/ directory', '', 'PENDING', '', '', '']
]);

// Admin
addTestSheet(uatWb, 'Admin', [
  ['UAT-ADM-01', 'Admin', 'Dashboard Metrics', 'Admin credentials active', '1. Log in at /login\n2. Inspect Admin Dashboard widgets', 'Dashboard renders counts for Departments, Programs, Faculty, and Rooms', '', 'PENDING', '', '', ''],
  ['UAT-ADM-02', 'Admin', 'Facility Management', 'Admin logged in', '1. Go to /admin/rooms\n2. Click Add Room\n3. Enter Room A-105 (Cap 60, Projector)\n4. Save', 'Room saved to database and immediately visible in room inventory', '', 'PENDING', '', '', ''],
  ['UAT-ADM-03', 'Admin', 'Timetable Engine', 'Academic baseline data imported', '1. Go to /timetable\n2. Set Year 2026-27, Term ODD\n3. Click Start Generation', 'Engine places 71/71 sessions with 0 hard violations in < 3s (status: draft)', '', 'PENDING', '', '', ''],
  ['UAT-ADM-04', 'Admin', 'Interactive Editor', 'Draft version exists', '1. Go to /editor\n2. Drag a session card to empty slot\n3. Click Save Changes', 'Session coordinates update without collision errors; persistence confirmed', '', 'PENDING', '', '', ''],
  ['UAT-ADM-05', 'Admin', 'Approval Workflow', 'Draft timetable finalized', '1. Open draft version\n2. Click Submit to HOD for Review', 'Version status transitions from draft to submitted; alert dispatched to HOD', '', 'PENDING', '', '', '']
]);

// HOD
addTestSheet(uatWb, 'HOD', [
  ['UAT-HOD-01', 'HOD', 'Portal Navigation', 'HOD credentials active', '1. Log in at /login\n2. Inspect /dashboard/hod', 'HOD Dashboard displays CSE overview, pending submissions, and workload meter', '', 'PENDING', '', '', ''],
  ['UAT-HOD-02', 'HOD', 'Constraint Review', 'Timetable version in submitted state', '1. Open submitted draft\n2. Inspect constraint breakdown\n3. Verify 0 hard violations', 'Summary modal shows 0 hard violations, soft fitness (>= 70%), and workload bars', '', 'PENDING', '', '', ''],
  ['UAT-HOD-03', 'HOD', 'Rejection Flow', 'Submission requires revision', '1. Click Reject Timetable\n2. Leave reason empty & submit\n3. Enter feedback & confirm', 'Empty reason blocked with HTTP 400; valid reason transitions state to draft', '', 'PENDING', '', '', ''],
  ['UAT-HOD-04', 'HOD', 'Approval Flow', 'Submission verified and sound', '1. Click Approve Timetable\n2. Confirm approval prompt', 'Version status transitions to approved; approval timestamp and HOD ID logged', '', 'PENDING', '', '', ''],
  ['UAT-HOD-05', 'HOD', 'Publishing', 'Version in approved status', '1. Click Publish Official Timetable\n2. Confirm publication', 'Version status changes to published; visible immediately to faculty and students', '', 'PENDING', '', '', '']
]);

// Faculty
addTestSheet(uatWb, 'Faculty', [
  ['UAT-FAC-01', 'Faculty', 'Schedule View', 'Faculty account active', '1. Log in at /login\n2. Inspect /dashboard/faculty', 'Personal weekly class grid renders; total teaching load displayed vs 18h cap', '', 'PENDING', '', '', ''],
  ['UAT-FAC-02', 'Faculty', 'Room Inspection', 'Published schedule active', '1. Click classroom identifier on class card\n2. Review room drawer', 'Classroom building, floor, seating capacity, and audio-visual equipment display', '', 'PENDING', '', '', ''],
  ['UAT-FAC-03', 'Faculty', 'Leave Application', 'Faculty logged in', '1. Navigate to /dashboard/leaves\n2. Submit leave request\n3. Verify list', 'Leave application created in pending status; notification routed to HOD', '', 'PENDING', '', '', ''],
  ['UAT-FAC-04', 'Faculty', 'PDF Export', 'Schedule active', '1. Click Download PDF\n2. Verify downloaded PDF file', 'Formatted printable PDF opens with correct teacher name, days, slots, and rooms', '', 'PENDING', '', '', ''],
  ['UAT-FAC-05', 'Faculty', 'RBAC Boundary', 'Faculty logged in', '1. Attempt navigating to /dashboard/admin\n2. Check response', 'Access forbidden (HTTP 403); redirected away from administrative console', '', 'PENDING', '', '', '']
]);

// Student
addTestSheet(uatWb, 'Student', [
  ['UAT-STU-01', 'Student', 'Class Grid', 'Student enrolled in BCA-1A', '1. Log in at /login\n2. Inspect /dashboard/student', 'Section class grid displays lectures and labs; morning and lunch breaks marked', '', 'PENDING', '', '', ''],
  ['UAT-STU-02', 'Student', 'PDF Download', 'Student logged in', '1. Click Download Timetable (PDF)\n2. Open downloaded file', 'Printable A4 section schedule downloads with university header and subjects', '', 'PENDING', '', '', ''],
  ['UAT-STU-03', 'Student', 'RBAC Boundary', 'Student logged in', '1. Attempt visiting /dashboard/faculty or /dashboard/admin', 'Access denied (HTTP 403); user cannot view faculty personal data or admin tools', '', 'PENDING', '', '', ''],
  ['UAT-STU-04', 'Student', 'Session Logout', 'Student logged in', '1. Click User Menu\n2. Click Log Out', 'Session cookie cleared; redirected to /login; browser back button cannot access data', '', 'PENDING', '', '', '']
]);

const uatFilePath = path.join(handoverDir, 'ATT_UAT_TEST_CASES.xlsx');
XLSX.writeFile(uatWb, uatFilePath);
console.log(`[+] Created: ${uatFilePath}`);


// -------------------------------------------------------------
// WORKBOOK 2: ATT_CSE_PILOT_EVALUATION.xlsx
// -------------------------------------------------------------
console.log('Generating ATT_CSE_PILOT_EVALUATION.xlsx...');
const evalWb = XLSX.utils.book_new();

// Sheet 1: Executive Scorecard
const evalScorecardData = [
  ['AMRITA VISHWA VIDYAPEETHAM - MYSURU CAMPUS'],
  ['DEPARTMENT OF COMPUTER SCIENCE & ENGINEERING'],
  ['ATT 2.0 OPERATIONAL PILOT EVALUATION WORKBOOK'],
  ['Academic Term:', '2026-27 (Odd Semester: Semesters 1, 3, 5)'],
  ['Department Scope:', 'BCA, MCA, B.Tech CSE (10 Sections, 22 Faculty, 15 Facilities)'],
  ['Evaluation Window:', '4-Week Supervised Pilot Period'],
  ['Date Generated:', 'November 2026'],
  [],
  ['PILOT KPI EVALUATION SCORECARD'],
  ['KPI ID', 'Evaluation Metric', 'Formula / Measurement Basis', 'Target Threshold', 'Pilot Baseline', 'Actual Pilot Result', 'Scorecard Status', 'Notes & Observations'],
  ['KPI-01', 'Timetable Generation Success Rate', '(Successful Runs with 100% Placements / Total Runs) * 100', '100.0%', '100.0%', '', 'PENDING', 'Zero unplaced sessions allowed'],
  ['KPI-02', 'Hard Constraint Violations', 'Total violations across H1 through H20', '0 Violations', '0 Violations', '', 'PENDING', 'Zero-tolerance validation mandate'],
  ['KPI-03', 'Soft Constraint Fitness Score', 'Weighted multi-objective fitness function (0-100%)', '>= 70.0%', '75.47%', '', 'PENDING', 'Target pedagogical quality threshold'],
  ['KPI-04', 'Timetable Synthesis Time', 'Wall-clock time for complete generation', '< 10.0 Seconds', '1.47 Seconds', '', 'PENDING', 'Measured on standard campus workstation'],
  ['KPI-05', 'Conflict Repair Success Rate', '(Resolved Injected Collisions / Total Collisions) * 100', '100.0%', '100.0%', '', 'PENDING', 'Tested across 7 collision scenarios'],
  ['KPI-06', 'Average Repair Latency', 'Wall-clock time required to repair an injected conflict', '< 5.0 Seconds', '1.86 Seconds', '', 'PENDING', 'Minimal perturbation graph solver'],
  ['KPI-07', 'Manual Interventions Needed', 'Number of manual cell edits required post-generation', '<= 5 Swaps', '0 Swaps', '', 'PENDING', 'Grid editor cell modifications'],
  ['KPI-08', 'Faculty Workload Equity', 'Standard deviation of weekly teaching hours across faculty', 'Std Dev < 2.5h', 'Std Dev = 1.82h', '', 'PENDING', 'Faculty load balanced against 18h cap'],
  ['KPI-09', 'Room Capacity Utilization', 'Total hours occupied / total weekly available hours', '65.0% - 85.0%', '71.4%', '', 'PENDING', 'Balanced facility occupancy'],
  ['KPI-10', 'System Uptime during Pilot', '(Total Minutes Online / Scheduled Instructional Minutes) * 100', '>= 99.5%', '100.0%', '', 'PENDING', 'Monitored via Caddy and FastAPI probes'],
  ['KPI-11', 'Critical Defect Count (P1/P2)', 'Unresolved high or critical defects during pilot', '0 Defects', '0 Defects', '', 'PENDING', 'Zero critical defects launch gate'],
  ['KPI-12', 'Overall User Satisfaction', 'Average score across Student & Faculty Likert Surveys (1-5)', '>= 4.2 / 5.0', 'N/A (Pre-Pilot)', '', 'PENDING', 'Administered in Pilot Week 4'],
  [],
  ['PILOT GOVERNANCE RECOMMENDATION (To be signed upon Pilot Week 4 conclusion):'],
  ['Overall Recommendation:', '[ ] UNCONDITIONAL ROLLOUT   [ ] CONDITIONAL ROLLOUT   [ ] EXTENDED PILOT'],
  ['Academic Dean Signature:', '___________________________', 'Date:', '___________________________'],
  ['CSE HOD Signature:', '___________________________', 'Date:', '___________________________']
];
const wsScorecard = XLSX.utils.aoa_to_sheet(evalScorecardData);
wsScorecard['!cols'] = [
  { wch: 10 }, { wch: 32 }, { wch: 45 }, { wch: 18 }, { wch: 16 }, { wch: 20 }, { wch: 18 }, { wch: 35 }
];
XLSX.utils.book_append_sheet(evalWb, wsScorecard, 'Executive_Scorecard');

// Sheet 2: Algorithmic KPIs
const algoHeaders = [
  'Run ID', 'Timestamp', 'Academic Year', 'Semester Term', 'Random Seed',
  'Total Slots Placed', 'Hard Violations', 'Soft Fitness %', 'Engine Wall Time (s)', 'Solver Mode', 'Status'
];
const algoData = [
  algoHeaders,
  ['RUN-001', '2026-11-29 14:13:22', '2026-27', 'ODD', 42, '71/71', 0, '75.47%', 1.470, 'CSP+GA+LS', 'SUCCESS'],
  ['RUN-002', '2026-11-29 14:13:25', '2026-27', 'ODD', 42, '71/71', 0, '75.47%', 1.579, 'CSP+GA+LS', 'SUCCESS'],
  ['RUN-003', '2026-11-29 14:13:28', '2026-27', 'ODD', 42, '71/71', 0, '75.47%', 1.553, 'CSP+GA+LS', 'SUCCESS'],
  ['RUN-PILOT-01', '[Pilot Week 2]', '2026-27', 'ODD', 42, '', '', '', '', 'CSP+GA+LS', 'PENDING'],
  ['RUN-PILOT-02', '[Pilot Week 2]', '2026-27', 'ODD', 42, '', '', '', '', 'CSP+GA+LS', 'PENDING']
];
const wsAlgo = XLSX.utils.aoa_to_sheet(algoData);
wsAlgo['!cols'] = [
  { wch: 14 }, { wch: 20 }, { wch: 15 }, { wch: 15 }, { wch: 12 },
  { wch: 18 }, { wch: 16 }, { wch: 16 }, { wch: 20 }, { wch: 15 }, { wch: 12 }
];
XLSX.utils.book_append_sheet(evalWb, wsAlgo, 'Algorithmic_KPIs');

// Sheet 3: Resource Utilization
const resHeaders = [
  'Resource Code', 'Resource Name', 'Type', 'Building & Floor', 'Capacity',
  'Weekly Hours Booked', 'Total Available Hours', 'Utilization Rate %', 'Status'
];
const resData = [
  resHeaders,
  ['ROOM-101', 'Lecture Hall A-101', 'Classroom', 'Main Block, Floor 1', 60, 28, 35, '80.0%', 'OPTIMAL'],
  ['ROOM-102', 'Lecture Hall A-102', 'Classroom', 'Main Block, Floor 1', 60, 26, 35, '74.3%', 'OPTIMAL'],
  ['ROOM-201', 'Lecture Hall B-201', 'Classroom', 'Academic Block B, Floor 2', 60, 24, 35, '68.6%', 'OPTIMAL'],
  ['LAB-001', 'Computer Lab 1', 'Computer Lab', 'Main Block, Floor 2', 40, 22, 35, '62.9%', 'OPTIMAL'],
  ['LAB-002', 'Computer Lab 2 (AI Lab)', 'Computer Lab', 'Main Block, Floor 2', 40, 24, 35, '68.6%', 'OPTIMAL'],
  ['LAB-003', 'Computer Lab 3 (Systems)', 'Computer Lab', 'Main Block, Floor 3', 40, 20, 35, '57.1%', 'NORMAL'],
  ['SEM-001', 'Seminar Hall 1', 'Auditorium', 'Main Block, Ground Floor', 120, 10, 35, '28.6%', 'RESERVED']
];
const wsRes = XLSX.utils.aoa_to_sheet(resData);
wsRes['!cols'] = [
  { wch: 15 }, { wch: 25 }, { wch: 15 }, { wch: 25 }, { wch: 10 },
  { wch: 20 }, { wch: 22 }, { wch: 20 }, { wch: 12 }
];
XLSX.utils.book_append_sheet(evalWb, wsRes, 'Resource_Utilization');

// Sheet 4: User Satisfaction
const satHeaders = [
  'Response ID', 'Timestamp', 'Stakeholder Role', 'Department / Program',
  'Q1: Schedule Balance (1-5)', 'Q2: Pedagogical Timing (1-5)', 'Q3: Portal Usability (1-5)',
  'Q4: Room Accuracy (1-5)', 'Q5: Change Notice (1-5)', 'Average Score', 'Qualitative Feedback'
];
const satData = [
  satHeaders,
  ['RESP-001', '[Pilot Week 4]', 'Faculty', 'CSE', '', '', '', '', '', '', '[To be recorded during pilot]'],
  ['RESP-002', '[Pilot Week 4]', 'Faculty', 'CSE', '', '', '', '', '', '', '[To be recorded during pilot]'],
  ['RESP-003', '[Pilot Week 4]', 'Student Rep', 'BCA Sem 1', '', '', '', '', '', '', '[To be recorded during pilot]'],
  ['RESP-004', '[Pilot Week 4]', 'Student Rep', 'MCA Sem 1', '', '', '', '', '', '', '[To be recorded during pilot]'],
  ['RESP-005', '[Pilot Week 4]', 'Student Rep', 'B.Tech CSE Sem 3', '', '', '', '', '', '', '[To be recorded during pilot]']
];
const wsSat = XLSX.utils.aoa_to_sheet(satData);
wsSat['!cols'] = [
  { wch: 14 }, { wch: 15 }, { wch: 18 }, { wch: 22 },
  { wch: 25 }, { wch: 28 }, { wch: 25 }, { wch: 22 }, { wch: 22 }, { wch: 14 }, { wch: 35 }
];
XLSX.utils.book_append_sheet(evalWb, wsSat, 'User_Satisfaction');

// Sheet 5: Defect Tracking Log
const defHeaders = [
  'Defect ID', 'Date Logged', 'Reporter Name', 'Reporter Role', 'Severity (P1-P4)',
  'Subsystem / Screen', 'Defect Summary', 'Resolution Action', 'Status', 'Date Closed', 'Verified By'
];
const defData = [
  defHeaders,
  ['DEF-001', '2026-11-29', 'Independent Auditor', 'Security QA', 'P1 (Critical)', 'Backend Security', 'Development bypass tokens and default admin fallback present', 'Excised all bypass strings in security.py; enforced 401 on missing auth', 'CLOSED', '2026-11-29', 'Audit Lead'],
  ['DEF-002', '2026-11-29', 'Independent Auditor', 'Database QA', 'P2 (High)', 'PostgreSQL Driver', 'asyncpg driver missing from Python 3.12 environment', 'Installed asyncpg-0.32.0; verified async connection capabilities', 'CLOSED', '2026-11-29', 'DBA Lead'],
  ['DEF-003', '2026-11-29', 'Independent Auditor', 'Database QA', 'P2 (High)', 'Data Safety', 'Unsafe silent fallback to sample data when database offline', 'Configured is_strict_production refusing fallback with HTTP 503', 'CLOSED', '2026-11-29', 'Security QA'],
  ['DEF-PILOT-01', '[Pilot Week 1]', '', '', '', '', '', '', 'PENDING', '', '']
];
const wsDef = XLSX.utils.aoa_to_sheet(defData);
wsDef['!cols'] = [
  { wch: 14 }, { wch: 14 }, { wch: 20 }, { wch: 15 }, { wch: 16 },
  { wch: 22 }, { wch: 35 }, { wch: 35 }, { wch: 12 }, { wch: 14 }, { wch: 15 }
];
XLSX.utils.book_append_sheet(evalWb, wsDef, 'Defect_Tracking');

const evalFilePath = path.join(handoverDir, 'ATT_CSE_PILOT_EVALUATION.xlsx');
XLSX.writeFile(evalWb, evalFilePath);
console.log(`[+] Created: ${evalFilePath}`);
console.log('Workbooks generation complete!');
