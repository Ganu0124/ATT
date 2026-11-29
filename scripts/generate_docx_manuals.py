import os
import zipfile
from xml.sax.saxutils import escape

handover_dir = r"D:\ATT\handover"

manuals = [
    {
        "md": "ATT_ADMINISTRATOR_MANUAL.md",
        "docx": "ATT_ADMINISTRATOR_MANUAL.docx",
        "title": "ATT 2.0: Administrator Operations Manual"
    },
    {
        "md": "ATT_HOD_COORDINATOR_MANUAL.md",
        "docx": "ATT_HOD_COORDINATOR_MANUAL.docx",
        "title": "ATT 2.0: HOD & Coordinator Manual"
    },
    {
        "md": "ATT_FACULTY_USER_MANUAL.md",
        "docx": "ATT_FACULTY_USER_MANUAL.docx",
        "title": "ATT 2.0: Faculty User Manual"
    },
    {
        "md": "ATT_STUDENT_USER_MANUAL.md",
        "docx": "ATT_STUDENT_USER_MANUAL.docx",
        "title": "ATT 2.0: Student User Manual"
    }
]

CONTENT_TYPES_XML = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
  <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
  <Default Extension="xml" ContentType="application/xml"/>
  <Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>
  <Override PartName="/word/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.styles+xml"/>
</Types>"""

RELS_XML = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/>
</Relationships>"""

WORD_RELS_XML = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>
</Relationships>"""

STYLES_XML = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:styles xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">
  <w:docDefaults>
    <w:rPrDefault>
      <w:rPr>
        <w:rFonts w:ascii="Calibri" w:hAnsi="Calibri" w:cs="Calibri"/>
        <w:sz w:val="22"/>
        <w:color w:val="222222"/>
      </w:rPr>
    </w:rPrDefault>
  </w:docDefaults>
</w:styles>"""

def md_line_to_docx_p(line):
    line = line.strip()
    if not line:
        return '<w:p><w:pPr><w:spacing w:after="80"/></w:pPr></w:p>'

    if line.startswith("# "):
        text = escape(line[2:].strip())
        return f"""<w:p>
  <w:pPr>
    <w:spacing w:before="360" w:after="160"/>
    <w:pBdr><w:bottom w:val="single" w:sz="12" w:space="4" w:color="1E3A8A"/></w:pBdr>
  </w:pPr>
  <w:r>
    <w:rPr><w:b/><w:sz w:val="34"/><w:color w:val="1E3A8A"/></w:rPr>
    <w:t>{text}</w:t>
  </w:r>
</w:p>"""
    elif line.startswith("## "):
        text = escape(line[3:].strip())
        return f"""<w:p>
  <w:pPr><w:spacing w:before="240" w:after="100"/></w:pPr>
  <w:r>
    <w:rPr><w:b/><w:sz w:val="28"/><w:color w:val="1E3A8A"/></w:rPr>
    <w:t>{text}</w:t>
  </w:r>
</w:p>"""
    elif line.startswith("### "):
        text = escape(line[4:].strip())
        return f"""<w:p>
  <w:pPr><w:spacing w:before="160" w:after="80"/></w:pPr>
  <w:r>
    <w:rPr><w:b/><w:sz w:val="24"/><w:color w:val="374151"/></w:rPr>
    <w:t>{text}</w:t>
  </w:r>
</w:p>"""
    elif line.startswith("---"):
        return """<w:p>
  <w:pPr>
    <w:spacing w:before="100" w:after="100"/>
    <w:pBdr><w:bottom w:val="single" w:sz="6" w:space="1" w:color="D1D5DB"/></w:pBdr>
  </w:pPr>
</w:p>"""
    elif line.startswith(("- ", "* ")):
        text = line[2:].strip()
        runs = parse_runs(text)
        return f"""<w:p>
  <w:pPr><w:ind w:left="400"/><w:spacing w:after="80"/></w:pPr>
  <w:r><w:rPr><w:b/><w:color w:val="1E3A8A"/></w:rPr><w:t>• </w:t></w:r>
  {runs}
</w:p>"""
    elif line[0:3].replace(".", "").isdigit():
        runs = parse_runs(line)
        return f"""<w:p>
  <w:pPr><w:ind w:left="400"/><w:spacing w:after="80"/></w:pPr>
  {runs}
</w:p>"""
    else:
        runs = parse_runs(line)
        return f"""<w:p>
  <w:pPr><w:spacing w:after="120"/></w:pPr>
  {runs}
</w:p>"""

def parse_runs(text):
    # Parses bold **text**
    parts = text.split("**")
    runs_xml = []
    is_bold = False
    for p in parts:
        if not p:
            is_bold = not is_bold
            continue
        escaped = escape(p)
        if is_bold:
            runs_xml.append(f'<w:r><w:rPr><w:b/></w:rPr><w:t xml:space="preserve">{escaped}</w:t></w:r>')
        else:
            runs_xml.append(f'<w:r><w:t xml:space="preserve">{escaped}</w:t></w:r>')
        is_bold = not is_bold
    return "".join(runs_xml)

def convert_md_to_docx(md_path, docx_path):
    with open(md_path, "r", encoding="utf-8") as f:
        md_text = f.read()

    lines = md_text.splitlines()
    paragraphs = []
    for line in lines:
        p_xml = md_line_to_docx_p(line)
        paragraphs.append(p_xml)

    body_xml = "\n".join(paragraphs)
    document_xml = f"""<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">
  <w:body>
    {body_xml}
    <w:sectPr>
      <w:pgSz w:w="11906" w:h="16838"/>
      <w:pgMar w:top="1440" w:right="1440" w:bottom="1440" w:left="1440"/>
    </w:sectPr>
  </w:body>
</w:document>"""

    with zipfile.ZipFile(docx_path, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", CONTENT_TYPES_XML)
        z.writestr("_rels/.rels", RELS_XML)
        z.writestr("word/_rels/document.xml.rels", WORD_RELS_XML)
        z.writestr("word/document.xml", document_xml.encode("utf-8"))
        z.writestr("word/styles.xml", STYLES_XML)

    print(f"[+] Created DOCX: {docx_path} ({os.path.getsize(docx_path)} bytes)")

def main():
    print("Generating Editable DOCX Manuals...")
    for m in manuals:
        md_file = os.path.join(handover_dir, m["md"])
        docx_file = os.path.join(handover_dir, m["docx"])
        if os.path.exists(md_file):
            convert_md_to_docx(md_file, docx_file)
        else:
            print(f"[-] Missing: {md_file}")
    print("DOCX generation complete!")

if __name__ == "__main__":
    main()
