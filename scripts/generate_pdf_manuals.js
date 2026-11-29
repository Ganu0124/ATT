const fs = require('fs');
const path = require('path');
const { jsPDF } = require(path.resolve(__dirname, '../frontend/node_modules/jspdf'));

const handoverDir = path.resolve('D:/ATT/handover');

const manuals = [
  {
    md: 'ATT_ADMINISTRATOR_MANUAL.md',
    pdf: 'ATT_ADMINISTRATOR_MANUAL.pdf',
    title: 'ATT 2.0: Administrator Operations Manual'
  },
  {
    md: 'ATT_HOD_COORDINATOR_MANUAL.md',
    pdf: 'ATT_HOD_COORDINATOR_MANUAL.pdf',
    title: 'ATT 2.0: HOD & Coordinator Manual'
  },
  {
    md: 'ATT_FACULTY_USER_MANUAL.md',
    pdf: 'ATT_FACULTY_USER_MANUAL.pdf',
    title: 'ATT 2.0: Faculty User Manual'
  },
  {
    md: 'ATT_STUDENT_USER_MANUAL.md',
    pdf: 'ATT_STUDENT_USER_MANUAL.pdf',
    title: 'ATT 2.0: Student User Manual'
  }
];

function markdownToPdf(manual) {
  const mdPath = path.join(handoverDir, manual.md);
  const pdfPath = path.join(handoverDir, manual.pdf);

  if (!fs.existsSync(mdPath)) {
    console.error(`Missing markdown file: ${mdPath}`);
    return;
  }

  const rawText = fs.readFileSync(mdPath, 'utf8');
  const lines = rawText.split('\n');

  const doc = new jsPDF({
    orientation: 'portrait',
    unit: 'mm',
    format: 'a4'
  });

  const pageWidth = doc.internal.pageSize.getWidth();
  const pageHeight = doc.internal.pageSize.getHeight();
  const margin = 15;
  const contentWidth = pageWidth - (margin * 2);

  let y = margin + 10;

  // Header banner on first page
  doc.setFillColor(30, 58, 138); // Dark institutional blue
  doc.rect(margin, margin, contentWidth, 14, 'F');
  doc.setTextColor(255, 255, 255);
  doc.setFontSize(12);
  doc.setFont('helvetica', 'bold');
  doc.text('AMRITA VISHWA VIDYAPEETHAM - MYSURU CAMPUS', margin + 4, margin + 9);

  y = margin + 22;

  // Process markdown lines
  for (let i = 0; i < lines.length; i++) {
    let line = lines[i].trimEnd();

    // Check for page overflow
    if (y > pageHeight - margin - 10) {
      doc.addPage();
      y = margin + 5;
    }

    if (!line) {
      y += 4;
      continue;
    }

    if (line.startsWith('# ')) {
      // Title
      doc.setTextColor(17, 24, 39);
      doc.setFontSize(16);
      doc.setFont('helvetica', 'bold');
      const text = line.replace(/^#\s+/, '');
      const wrapped = doc.splitTextToSize(text, contentWidth);
      doc.text(wrapped, margin, y);
      y += wrapped.length * 7 + 3;
    } else if (line.startsWith('## ')) {
      // Heading 2
      if (y > pageHeight - margin - 20) {
        doc.addPage();
        y = margin + 5;
      }
      doc.setTextColor(30, 58, 138);
      doc.setFontSize(13);
      doc.setFont('helvetica', 'bold');
      const text = line.replace(/^##\s+/, '');
      const wrapped = doc.splitTextToSize(text, contentWidth);
      doc.text(wrapped, margin, y);
      y += wrapped.length * 6 + 2;
    } else if (line.startsWith('### ')) {
      // Heading 3
      doc.setTextColor(55, 65, 81);
      doc.setFontSize(11);
      doc.setFont('helvetica', 'bold');
      const text = line.replace(/^###\s+/, '');
      const wrapped = doc.splitTextToSize(text, contentWidth);
      doc.text(wrapped, margin, y);
      y += wrapped.length * 5 + 2;
    } else if (line.startsWith('---')) {
      // Divider
      doc.setDrawColor(209, 213, 219);
      doc.line(margin, y, pageWidth - margin, y);
      y += 4;
    } else if (line.startsWith('- ') || line.startsWith('* ')) {
      // Bullet point
      doc.setTextColor(31, 41, 55);
      doc.setFontSize(9.5);
      doc.setFont('helvetica', 'normal');
      const text = '• ' + line.replace(/^[-*]\s+/, '');
      const wrapped = doc.splitTextToSize(text, contentWidth - 4);
      doc.text(wrapped, margin + 2, y);
      y += wrapped.length * 4.5 + 1;
    } else if (/^\d+\.\s/.test(line)) {
      // Numbered list
      doc.setTextColor(31, 41, 55);
      doc.setFontSize(9.5);
      doc.setFont('helvetica', 'normal');
      const wrapped = doc.splitTextToSize(line, contentWidth - 4);
      doc.text(wrapped, margin + 2, y);
      y += wrapped.length * 4.5 + 1;
    } else {
      // Regular paragraph
      doc.setTextColor(55, 65, 81);
      doc.setFontSize(9.5);
      doc.setFont('helvetica', 'normal');
      // Strip markdown bold / italic formatting for clean PDF text
      const cleanText = line.replace(/\*\*(.*?)\*\*/g, '$1').replace(/\*(.*?)\*/g, '$1');
      const wrapped = doc.splitTextToSize(cleanText, contentWidth);
      doc.text(wrapped, margin, y);
      y += wrapped.length * 4.5 + 1;
    }
  }

  // Add page numbers
  const totalPages = doc.internal.getNumberOfPages();
  for (let p = 1; p <= totalPages; p++) {
    doc.setPage(p);
    doc.setFontSize(8);
    doc.setTextColor(156, 163, 175);
    doc.setFont('helvetica', 'normal');
    doc.text(
      `ATT 2.0 Academic Handover | Page ${p} of ${totalPages}`,
      pageWidth / 2,
      pageHeight - 8,
      { align: 'center' }
    );
  }

  doc.save(pdfPath);
  console.log(`[+] Generated PDF: ${pdfPath} (${totalPages} pages)`);
}

console.log('Generating PDF Manuals via jsPDF...');
for (const m of manuals) {
  markdownToPdf(m);
}
console.log('PDF generation complete!');
