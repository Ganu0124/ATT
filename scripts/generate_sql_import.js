const fs = require('fs');
const path = require('path');

const order = [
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
  'elective_group_subjects.csv',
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

let sql = '-- ============================================================\n';
sql += '-- ATT System — Instant Seed Script with all 21 CSV Datasets\n';
sql += '-- Run this in Supabase SQL Editor if you prefer 1-click import\n';
sql += '-- ============================================================\n\n';
sql += 'SET session_replication_role = replica;\n\n';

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

order.forEach(file => {
  const tableName = file.replace('.csv', '');
  const filePath = path.join(__dirname, '..', 'supabase_sample_data', file);
  if (!fs.existsSync(filePath)) return;

  const raw = fs.readFileSync(filePath, 'utf-8').trim();
  const lines = raw.split(/\r?\n/).filter(l => l.trim().length > 0);
  if (lines.length <= 1) return;

  const headerCols = parseCSVLine(lines[0]);
  sql += `-- ─── ${tableName.toUpperCase()} (${lines.length - 1} records) ───\n`;

  const valuesArr = [];
  for (let i = 1; i < lines.length; i++) {
    const row = parseCSVLine(lines[i]);
    const valStrings = row.map(v => {
      const trimmed = v.trim();
      if (trimmed === '' || trimmed === 'null' || trimmed === 'NULL') return 'NULL';
      if (trimmed.toLowerCase() === 'true') return 'TRUE';
      if (trimmed.toLowerCase() === 'false') return 'FALSE';
      if (!isNaN(trimmed) && trimmed !== '' && !trimmed.startsWith('0') && !trimmed.includes('-') && !trimmed.includes(':')) {
        return trimmed;
      }
      return "'" + trimmed.replace(/'/g, "''") + "'";
    });
    valuesArr.push(`(${valStrings.join(', ')})`);
  }

  for (let b = 0; b < valuesArr.length; b += 50) {
    const chunk = valuesArr.slice(b, b + 50);
    sql += `INSERT INTO public.${tableName} (${headerCols.join(', ')}) VALUES\n  ` + chunk.join(',\n  ') + `\nON CONFLICT (id) DO NOTHING;\n\n`;
  }
});

sql += 'SET session_replication_role = DEFAULT;\n';
const outPath = path.join(__dirname, 'supabase_import_all_data.sql');
fs.writeFileSync(outPath, sql);
console.log('Successfully generated scripts/supabase_import_all_data.sql');
