const fs = require('fs');
const path = require('path');
const XLSX = require(path.resolve(__dirname, '../frontend/node_modules/xlsx'));

const targetDir = path.resolve('D:/ATT/final_execution');
if (!fs.existsSync(targetDir)) {
  fs.mkdirSync(targetDir, { recursive: true });
}

console.log('Generating FINAL_REMAINING_TASKS.xlsx...');

const wb = XLSX.utils.book_new();

// Sheet 1: Master Remaining Tasks Register
const headers = [
  'Task ID', 'Category', 'Description', 'Owner (Role)', 'Priority',
  'Blocker Status', 'Action Required', 'Target Completion Date', 'Verification Command'
];

const rows = [
  [
    'TASK-REM-01',
    'Security & Cloud Infrastructure',
    'Rotate exposed Supabase JWT secret, anon key, and service_role key from repository history.',
    'Security Officer / Cloud DBA',
    'CRITICAL (P0)',
    'BLOCKED BY EXTERNAL AUTHORIZATION',
    'Generate new API keys in Supabase Cloud Dashboard. Update .env on production host. Never commit secrets to Git repository.',
    'Prior to Public Cloud Deployment',
    'python scripts/test_live_supabase_rest.py (expect 200 on authenticated endpoint)'
  ],
  [
    'TASK-REM-02',
    'Database & Security',
    'Execute least-privilege RLS policies on Supabase PostgreSQL (resolving HTTP 403 on PostgREST).',
    'Database Administrator (DBA)',
    'CRITICAL (P0)',
    'BLOCKED BY EXTERNAL AUTHORIZATION',
    'Run ATT_SUPABASE_MIGRATION.sql in Supabase SQL Editor. Grants SELECT/INSERT/UPDATE permissions to authenticated role.',
    'Prior to Public Cloud Deployment',
    'python scripts/test_live_supabase_rest.py (expect HTTP 200 on /departments)'
  ],
  [
    'TASK-REM-03',
    'Network & Infrastructure',
    'Provision DNS A/CNAME records for att.amrita.edu and att-api.amrita.edu.',
    'Campus ICT Administrator',
    'HIGH (P1)',
    'BLOCKED BY EXTERNAL AUTHORIZATION',
    'Add DNS A records pointing to staging/production server IP in campus DNS registrar.',
    'Prior to Campus-wide Public Access',
    'nslookup att.amrita.edu / ping att.amrita.edu'
  ],
  [
    'TASK-REM-04',
    'Network & Security',
    'Install Amrita institutional wildcard SSL certificate or Let\'s Encrypt on reverse proxy.',
    'Campus ICT / Systems Engineer',
    'HIGH (P1)',
    'BLOCKED BY EXTERNAL AUTHORIZATION',
    'Configure Nginx reverse proxy with /etc/ssl/certs/amrita_edu_chain.crt and redirect HTTP:80 to HTTPS:443.',
    'Prior to Campus-wide Public Access',
    'curl -I https://att.amrita.edu'
  ],
  [
    'TASK-REM-05',
    'DevOps & Disaster Recovery',
    'Register automated daily database backup script in Windows Task Scheduler on host server.',
    'Systems Administrator',
    'HIGH (P1)',
    'READY FOR HOST REGISTRATION',
    'Run schtasks /create /tn "ATT_Daily_Database_Backup" /tr "powershell -File D:\\ATT\\scripts\\ATT_POSTGRES_BACKUP.ps1" /sc daily /st 02:00 /ru SYSTEM.',
    'Prior to Pilot Commencement',
    'schtasks /query /tn "ATT_Daily_Database_Backup"'
  ],
  [
    'TASK-REM-06',
    'Quality Assurance & UAT',
    'Physical execution of 20 Human UAT scenarios on live workstation and mobile devices.',
    'UAT Team & Pilot Coordinators',
    'CRITICAL (P0)',
    'SCHEDULED FOR PILOT',
    'Perform all 20 tests in CSE_PILOT_HUMAN_UAT.xlsx, record actual results, verify 100% critical pass rate, and collect tester signatures.',
    'Pilot Week 1–2 (Dec 2026)',
    'Inspect completed CSE_PILOT_HUMAN_UAT.xlsx workbook'
  ],
  [
    'TASK-REM-07',
    'Academic Operations',
    'Execute 4-week supervised pilot in Department of Computer Science (71 sessions, 20 sections, 22 faculty).',
    'HOD (Dr. Manohar N.) & Pilot Coordinator',
    'HIGH (P1)',
    'READY FOR PILOT LAUNCH',
    'Deploy staging server on campus intranet, issue faculty and student logins, monitor daily timetable usage and conflict logs.',
    'Dec 2026 – Jan 2027',
    'Review daily pilot coordinator checklists in CSE_PILOT_DEPLOYMENT_GUIDE.md'
  ],
  [
    'TASK-REM-08',
    'Institutional Governance',
    'Formal Institutional Acceptance & Handover Sign-off across 10 campus governance roles.',
    'Associate Dean / Campus Director',
    'HIGH (P1)',
    'PENDING PILOT COMPLETION',
    'Review Pilot Completion Report, audit UAT results, verify DR drill logs, and physically sign 19_INSTITUTIONAL_SIGNOFF_CHECKLIST.docx.',
    'Post-Pilot (Jan 2027)',
    'Archived signed institutional sign-off document'
  ]
];

const wsTasks = XLSX.utils.aoa_to_sheet([headers, ...rows]);
XLSX.utils.book_append_sheet(wb, wsTasks, 'Remaining Tasks & Blockers');

// Sheet 2: Summary by Category & Owner
const catSummaryHeaders = ['Category', 'Total Tasks', 'Critical (P0)', 'High (P1)', 'Responsible Owner', 'Current Status'];
const catSummaryRows = [
  ['Security & Cloud Infrastructure', 1, 1, 0, 'Security Officer / Cloud DBA', 'BLOCKED BY EXTERNAL AUTHORIZATION'],
  ['Database & Security', 1, 1, 0, 'Database Administrator (DBA)', 'BLOCKED BY EXTERNAL AUTHORIZATION'],
  ['Network & Infrastructure', 2, 0, 2, 'Campus ICT Administrator', 'BLOCKED BY EXTERNAL AUTHORIZATION'],
  ['DevOps & Disaster Recovery', 1, 0, 1, 'Systems Administrator', 'READY FOR HOST REGISTRATION'],
  ['Quality Assurance & UAT', 1, 1, 0, 'UAT Team & Pilot Coordinators', 'SCHEDULED FOR PILOT'],
  ['Academic Operations', 1, 0, 1, 'HOD (Dr. Manohar N.) & Pilot Lead', 'READY FOR PILOT LAUNCH'],
  ['Institutional Governance', 1, 0, 1, 'Associate Dean / Campus Director', 'PENDING PILOT COMPLETION'],
  ['TOTAL', 8, 3, 5, 'Campus Institutional Roles', 'CONTROLLED STAGING READY']
];
const wsCatSummary = XLSX.utils.aoa_to_sheet([catSummaryHeaders, ...catSummaryRows]);
XLSX.utils.book_append_sheet(wb, wsCatSummary, 'Category Summary');

// Write workbook
const outPath = path.join(targetDir, 'FINAL_REMAINING_TASKS.xlsx');
XLSX.writeFile(wb, outPath);
console.log(`Successfully generated ${outPath}`);
