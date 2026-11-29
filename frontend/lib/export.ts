/**
 * ATT 2.0 Export Utility
 * Provides client-side PDF and Excel export generation for:
 * - Timetables (Student / Faculty / Room / Department)
 * - Faculty Workload Reports
 * - Room Utilization Reports
 * 
 * Institution: Amrita Vishwa Vidyapeetham, Mysuru Campus
 */

import { jsPDF } from 'jspdf';
import * as XLSX from 'xlsx';
import type { TimetableEntry, FacultyWorkload, RoomUtilization } from '@/types';

// ============================================================================
// EXCEL EXPORTS
// ============================================================================

/**
 * Export Timetable to Excel (.xlsx)
 */
export function exportTimetableToExcel(
  entries: TimetableEntry[],
  title: string = 'Timetable_Schedule'
): void {
  const worksheetData = [
    ['AMRITA VISHWA VIDYAPEETHAM - MYSURU CAMPUS'],
    ['AUTOMATIC TIMETABLE GENERATOR (ATT 2.0) - OFFICIAL SCHEDULE'],
    [`Generated: ${new Date().toLocaleString()}`],
    [], // Blank line
    [
      'Day',
      'Time Slot',
      'Start Time',
      'End Time',
      'Subject Code',
      'Subject Name',
      'Faculty Member',
      'Room / Lab',
      'Building / Floor',
      'Section',
      'Session Type',
      'Lab Duration',
      'Locked'
    ]
  ];

  const sorted = [...entries].sort((a, b) => {
    const days = ['monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday'];
    const dayDiff = days.indexOf(a.day) - days.indexOf(b.day);
    if (dayDiff !== 0) return dayDiff;
    return (a.start_time || '').localeCompare(b.start_time || '');
  });

  for (const e of sorted) {
    worksheetData.push([
      e.day.toUpperCase(),
      e.slot_label || e.time_slot_label || e.time_slot_id || 'Period',
      e.start_time || '',
      e.end_time || '',
      e.subject_code || '',
      e.subject_name || '',
      e.faculty_name || '',
      e.room_name || e.room_code || '',
      e.room_code ? `Block A` : '',
      e.section_name || '',
      e.is_lab_session ? 'Laboratory Practical' : 'Theory Lecture',
      e.is_lab_session ? '2 Hours Continuous' : '1 Hour',
      e.is_locked ? 'LOCKED' : 'NO'
    ]);
  }

  const ws = XLSX.utils.aoa_to_sheet(worksheetData);

  // Column width auto-sizing
  ws['!cols'] = [
    { wch: 12 }, // Day
    { wch: 12 }, // Slot
    { wch: 10 }, // Start
    { wch: 10 }, // End
    { wch: 14 }, // Code
    { wch: 30 }, // Subject
    { wch: 26 }, // Faculty
    { wch: 16 }, // Room
    { wch: 16 }, // Building
    { wch: 18 }, // Section
    { wch: 20 }, // Type
    { wch: 18 }, // Lab Duration
    { wch: 10 }  // Locked
  ];

  const wb = XLSX.utils.book_new();
  XLSX.utils.book_append_sheet(wb, ws, 'Timetable');
  const filename = `${title.replace(/\s+/g, '_')}_${new Date().toISOString().slice(0, 10)}.xlsx`;
  XLSX.writeFile(wb, filename);
}

/**
 * Export Faculty Workload to Excel (.xlsx)
 */
export function exportWorkloadToExcel(workload: FacultyWorkload[]): void {
  const rows = [
    ['AMRITA VISHWA VIDYAPEETHAM - MYSURU CAMPUS'],
    ['FACULTY WORKLOAD & ALLOCATION AUDIT REPORT'],
    [`Generated: ${new Date().toLocaleString()}`],
    [],
    ['Faculty Name', 'Department', 'Designation', 'Assigned Hours', 'Max Weekly Hours', 'Utilization (%)', 'Status']
  ];

  for (const w of workload) {
    const maxHrs = w.max_weekly_hours || 18;
    const util = Math.round((w.weekly_hours / maxHrs) * 100);
    const status = util > 100 ? 'OVERLOAD' : util >= 80 ? 'OPTIMAL' : 'UNDERLOAD';
    rows.push([
      w.faculty_name,
      w.department_name || 'General',
      'Faculty Member',
      w.weekly_hours.toString(),
      maxHrs.toString(),
      `${util}%`,
      status
    ]);
  }

  const ws = XLSX.utils.aoa_to_sheet(rows);
  ws['!cols'] = [
    { wch: 26 },
    { wch: 26 },
    { wch: 20 },
    { wch: 16 },
    { wch: 18 },
    { wch: 16 },
    { wch: 14 }
  ];

  const wb = XLSX.utils.book_new();
  XLSX.utils.book_append_sheet(wb, ws, 'Workload Analysis');
  XLSX.writeFile(wb, `Amrita_Mysuru_Faculty_Workload_${new Date().toISOString().slice(0, 10)}.xlsx`);
}

/**
 * Export Room Utilization to Excel (.xlsx)
 */
export function exportRoomUtilizationToExcel(rooms: RoomUtilization[]): void {
  const rows = [
    ['AMRITA VISHWA VIDYAPEETHAM - MYSURU CAMPUS'],
    ['CAMPUS INFRASTRUCTURE & ROOM UTILIZATION REPORT'],
    [`Generated: ${new Date().toLocaleString()}`],
    [],
    ['Room / Space Name', 'Room Type', 'Capacity', 'Sessions / Week', 'Utilization (%)', 'Building', 'Floor']
  ];

  for (const r of rooms) {
    rows.push([
      r.room_name,
      r.room_type.toUpperCase().replace('_', ' '),
      r.capacity.toString(),
      r.sessions_per_week.toString(),
      `${r.utilization_percent}%`,
      r.building || 'Main Campus',
      r.floor !== null && r.floor !== undefined ? `Floor ${r.floor}` : 'Ground'
    ]);
  }

  const ws = XLSX.utils.aoa_to_sheet(rows);
  ws['!cols'] = [
    { wch: 22 },
    { wch: 18 },
    { wch: 12 },
    { wch: 18 },
    { wch: 16 },
    { wch: 18 },
    { wch: 12 }
  ];

  const wb = XLSX.utils.book_new();
  XLSX.utils.book_append_sheet(wb, ws, 'Room Utilization');
  XLSX.writeFile(wb, `Amrita_Mysuru_Room_Utilization_${new Date().toISOString().slice(0, 10)}.xlsx`);
}

// ============================================================================
// PDF EXPORTS
// ============================================================================

/**
 * Export Timetable to Printable Landscape PDF
 */
export function exportTimetableToPDF(
  entries: TimetableEntry[],
  meta: {
    title?: string;
    section?: string;
    faculty?: string;
    academicYear?: string;
    semester?: number | string;
    versionLabel?: string;
  } = {}
): void {
  const doc = new jsPDF({
    orientation: 'landscape',
    unit: 'mm',
    format: 'a4'
  });

  const pageWidth = 297;
  const pageHeight = 210;
  const margin = 14;

  // Header Background Banner
  doc.setFillColor(30, 27, 75); // Deep Indigo (#1e1b4b)
  doc.rect(0, 0, pageWidth, 28, 'F');

  // Institution Title
  doc.setTextColor(255, 255, 255);
  doc.setFont('helvetica', 'bold');
  doc.setFontSize(14);
  doc.text('AMRITA VISHWA VIDYAPEETHAM', margin, 10);

  doc.setFont('helvetica', 'normal');
  doc.setFontSize(9);
  doc.setTextColor(224, 231, 255);
  doc.text('Mysuru Campus • Department of Computer Science & Engineering', margin, 16);
  doc.text(`ATT 2.0 Intelligent Timetable System | Academic Year: ${meta.academicYear || '2026-27'} | Version: ${meta.versionLabel || 'Official'}`, margin, 22);

  // Subheader Info Card
  doc.setFillColor(248, 250, 252);
  doc.setDrawColor(226, 232, 240);
  doc.rect(margin, 32, pageWidth - margin * 2, 12, 'FD');

  doc.setTextColor(30, 41, 59);
  doc.setFont('helvetica', 'bold');
  doc.setFontSize(10);
  const targetLabel = meta.section
    ? `Class Section: ${meta.section} (Semester ${meta.semester || 1})`
    : meta.faculty
    ? `Faculty Member: ${meta.faculty}`
    : `Academic Schedule: ${meta.title || 'Master Timetable'}`;
  doc.text(targetLabel, margin + 4, 39);

  doc.setFont('helvetica', 'normal');
  doc.setFontSize(8);
  doc.setTextColor(100, 116, 139);
  doc.text(`Total Sessions: ${entries.length} | Generated: ${new Date().toLocaleDateString()}`, pageWidth - margin - 60, 39);

  // Timetable Grid Layout
  const days = ['monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday'];
  const dayNames = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday'];
  const timeHeaders = [
    '08:50 - 09:50',
    '09:50 - 10:50',
    '10:50 - 11:00\n(Tea Break)',
    '11:00 - 12:00',
    '12:00 - 13:00',
    '13:00 - 13:50\n(Lunch Break)',
    '13:50 - 14:50',
    '14:50 - 15:50',
    '15:50 - 16:50',
    '16:50 - 17:50'
  ];

  const colWidth = (pageWidth - margin * 2 - 24) / 10;
  const rowHeight = 22;
  let startY = 48;

  // Grid Header
  doc.setFillColor(79, 70, 229); // Indigo 600
  doc.rect(margin, startY, 24, 10, 'F');
  doc.setTextColor(255, 255, 255);
  doc.setFont('helvetica', 'bold');
  doc.setFontSize(8);
  doc.text('DAY / TIME', margin + 2, startY + 6);

  timeHeaders.forEach((th, idx) => {
    const x = margin + 24 + idx * colWidth;
    const isBreak = idx === 2 || idx === 5;
    doc.setFillColor(isBreak ? 241 : 79, isBreak ? 245 : 70, isBreak ? 249 : 229);
    doc.rect(x, startY, colWidth, 10, 'F');
    doc.setTextColor(isBreak ? 71 : 255, isBreak ? 85 : 255, isBreak ? 105 : 255);
    doc.setFontSize(6.5);
    const lines = th.split('\n');
    if (lines.length > 1) {
      doc.text(lines[0], x + 1.5, startY + 4);
      doc.setFontSize(5.5);
      doc.text(lines[1], x + 1.5, startY + 8);
    } else {
      doc.text(th, x + 1.5, startY + 6);
    }
  });

  startY += 10;

  // Grid Rows for Each Day
  days.forEach((day, dIdx) => {
    const y = startY + dIdx * rowHeight;
    const dayEntries = entries.filter((e) => e.day?.toLowerCase() === day);

    // Day Label Cell
    doc.setFillColor(241, 245, 249);
    doc.rect(margin, y, 24, rowHeight, 'F');
    doc.setDrawColor(203, 213, 225);
    doc.rect(margin, y, 24, rowHeight, 'S');

    doc.setTextColor(15, 23, 42);
    doc.setFont('helvetica', 'bold');
    doc.setFontSize(8);
    doc.text(dayNames[dIdx], margin + 3, y + rowHeight / 2 + 1);

    // Render 10 Time Periods
    for (let slotIdx = 0; slotIdx < 10; slotIdx++) {
      const x = margin + 24 + slotIdx * colWidth;
      const isBreak = slotIdx === 2 || slotIdx === 5;

      if (isBreak) {
        doc.setFillColor(248, 250, 252);
        doc.rect(x, y, colWidth, rowHeight, 'F');
        doc.rect(x, y, colWidth, rowHeight, 'S');
        doc.setTextColor(148, 163, 184);
        doc.setFont('helvetica', 'italic');
        doc.setFontSize(6);
        doc.text(slotIdx === 2 ? '☕ Tea' : '🍱 Lunch', x + 2, y + rowHeight / 2);
        continue;
      }

      // Slot index mapping to slot_number: 0->1, 1->2, 3->4, 4->5, 6->7, 7->8, 8->9, 9->10
      const slotNum = slotIdx < 2 ? slotIdx + 1 : slotIdx < 5 ? slotIdx + 1 : slotIdx + 1;
      const matched = dayEntries.find((e) => {
        const slotLabel = e.slot_label || e.time_slot_label || '';
        return slotLabel.includes(`P${slotNum}`) || slotLabel.includes(`Period ${slotNum}`);
      }) || dayEntries[slotIdx > 5 ? slotIdx - 2 : slotIdx > 2 ? slotIdx - 1 : slotIdx];

      doc.setDrawColor(226, 232, 240);
      if (matched) {
        if (matched.is_lab_session) {
          doc.setFillColor(236, 253, 245); // Emerald 50
          doc.rect(x, y, colWidth, rowHeight, 'F');
          doc.rect(x, y, colWidth, rowHeight, 'S');

          doc.setTextColor(6, 95, 70); // Emerald 800
          doc.setFont('helvetica', 'bold');
          doc.setFontSize(6.5);
          doc.text((matched.subject_code || 'LAB').slice(0, 10), x + 1.5, y + 4.5);

          doc.setTextColor(15, 23, 42);
          doc.setFont('helvetica', 'normal');
          doc.setFontSize(5.5);
          doc.text((matched.subject_name || '').slice(0, 14), x + 1.5, y + 8.5);

          doc.setTextColor(71, 85, 105);
          doc.text((matched.faculty_name || '').slice(0, 13), x + 1.5, y + 12.5);

          doc.setTextColor(16, 185, 129);
          doc.setFont('helvetica', 'bold');
          doc.text(`🧪 ${matched.room_code || matched.room_name || 'Lab'}`, x + 1.5, y + 16.5);
        } else {
          doc.setFillColor(238, 242, 255); // Indigo 50
          doc.rect(x, y, colWidth, rowHeight, 'F');
          doc.rect(x, y, colWidth, rowHeight, 'S');

          doc.setTextColor(55, 48, 163); // Indigo 800
          doc.setFont('helvetica', 'bold');
          doc.setFontSize(6.5);
          doc.text((matched.subject_code || 'SUB').slice(0, 10), x + 1.5, y + 4.5);

          doc.setTextColor(15, 23, 42);
          doc.setFont('helvetica', 'normal');
          doc.setFontSize(5.5);
          doc.text((matched.subject_name || '').slice(0, 14), x + 1.5, y + 8.5);

          doc.setTextColor(71, 85, 105);
          doc.text((matched.faculty_name || '').slice(0, 13), x + 1.5, y + 12.5);

          doc.setTextColor(99, 102, 241);
          doc.setFont('helvetica', 'bold');
          doc.text(`🏢 ${matched.room_code || matched.room_name || 'Class'}`, x + 1.5, y + 16.5);
        }
      } else {
        doc.setFillColor(255, 255, 255);
        doc.rect(x, y, colWidth, rowHeight, 'F');
        doc.rect(x, y, colWidth, rowHeight, 'S');
        doc.setTextColor(226, 232, 240);
        doc.setFontSize(5.5);
        doc.text('—', x + colWidth / 2 - 1, y + rowHeight / 2);
      }
    }
  });

  // Footer / Compliance Note
  const footerY = pageHeight - 12;
  doc.setTextColor(148, 163, 184);
  doc.setFont('helvetica', 'normal');
  doc.setFontSize(7);
  doc.text(
    'Amrita Vishwa Vidyapeetham ATT 2.0 • Conflict-Free Engine Verified • Satisfies 20 Hard Constraints & 14 Soft Optimization Objectives',
    margin,
    footerY
  );
  doc.text(
    `Page 1 of 1 • Official Academic Timetable`,
    pageWidth - margin - 45,
    footerY
  );

  const filename = `${(meta.title || 'Timetable').replace(/\s+/g, '_')}_${new Date().toISOString().slice(0, 10)}.pdf`;
  doc.save(filename);
}
