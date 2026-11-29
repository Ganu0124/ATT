const fs = require('fs');
const path = require('path');

const csvDir = path.join(__dirname, '..', 'supabase_sample_data');

function parseCSV(text) {
  const lines = text.trim().split(/\r?\n/).filter(l => l.trim().length > 0);
  if (lines.length <= 1) return [];
  const headers = parseCSVLine(lines[0]);
  return lines.slice(1).map(line => {
    const vals = parseCSVLine(line);
    const obj = {};
    headers.forEach((h, idx) => {
      let val = vals[idx] !== undefined ? vals[idx].trim() : '';
      if (val === 'null' || val === 'NULL' || val === '') {
        obj[h.trim()] = null;
      } else if (val.toLowerCase() === 'true') {
        obj[h.trim()] = true;
      } else if (val.toLowerCase() === 'false') {
        obj[h.trim()] = false;
      } else if (!isNaN(val) && !val.startsWith('0') && !val.includes('-') && !val.includes(':') && !val.includes('.')) {
        obj[h.trim()] = parseInt(val, 10);
      } else if (!isNaN(val) && val.includes('.') && !val.includes('-')) {
        obj[h.trim()] = parseFloat(val);
      } else {
        obj[h.trim()] = val;
      }
    });
    return obj;
  });
}

function parseCSVLine(text) {
  const result = [];
  let cur = '';
  let inQuotes = false;
  for (let i = 0; i < text.length; i++) {
    const c = text[i];
    if (c === '"') {
      if (inQuotes && text[i + 1] === '"') {
        cur += '"';
        i++;
      } else {
        inQuotes = !inQuotes;
      }
    } else if (c === ',' && !inQuotes) {
      result.push(cur);
      cur = '';
    } else {
      cur += c;
    }
  }
  result.push(cur);
  return result;
}

const files = [
  'departments.csv',
  'programs.csv',
  'time_slots.csv',
  'rooms.csv',
  'elective_groups.csv',
  'profiles.csv',
  'faculty_details.csv',
  'faculty_availability.csv',
  'faculty_leaves.csv',
  'subjects.csv',
  'sections.csv',
  'student_enrollments.csv',
  'subject_assignments.csv',
  'timetable_versions.csv',
  'timetable_entries.csv',
  'attendance.csv',
  'conflicts.csv',
  'notifications.csv',
  'admin_activity.csv',
  'audit_logs.csv'
];

const datasets = {};
files.forEach(f => {
  const filePath = path.join(csvDir, f);
  if (fs.existsSync(filePath)) {
    const content = fs.readFileSync(filePath, 'utf-8');
    const name = f.replace('.csv', '');
    datasets[name] = parseCSV(content);
  }
});

let tsContent = '/**\n * Embedded Sample Dataset from supabase_sample_data/*.csv\n * Provides 100% offline fallback and realistic instant data for all dashboard pages.\n */\n\n';
tsContent += 'export const SAMPLE_DATA: Record<string, any[]> = ' + JSON.stringify(datasets, null, 2) + ';\n\n';

const outPath = path.join(__dirname, '..', 'frontend', 'lib', 'sample-data.ts');
fs.writeFileSync(outPath, tsContent);
console.log('Successfully generated frontend/lib/sample-data.ts');
