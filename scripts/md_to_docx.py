"""Convert structured Markdown documents (plans, facilitator runbooks) into formatted A4 Word (.docx) files."""
import re
import sys
from pathlib import Path
from docx import Document
from docx.shared import Cm, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn

DARK_BLUE = RGBColor(0x1F, 0x4E, 0x79)
HEADER_FILL = "D9E2F3"


def set_cell_shading(cell, fill_hex: str):
    shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>')
    cell._tc.get_or_add_tcPr().append(shd)


def set_table_borders(table, color="BFBFBF", sz="4"):
    tblPr = table._tbl.tblPr
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        f'<w:top w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:left w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:bottom w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:right w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:insideH w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:insideV w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'</w:tblBorders>'
    )
    tblPr.append(borders)


def set_cell_margins(cell, top=80, bottom=80, left=110, right=110):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement("w:tcMar")
    for m, val in [("top", top), ("bottom", bottom), ("left", left), ("right", right)]:
        node = OxmlElement(f"w:{m}")
        node.set(qn("w:w"), str(val))
        node.set(qn("w:type"), "dxa")
        tcMar.append(node)
    tcPr.append(tcMar)


def add_formatted_runs(para, text: str, font_size=12, base_bold=False, base_italic=False):
    text = text.replace("<br>", "\n")
    pattern = re.compile(r"(\*\*.*?\*\*|\*[^*]+?\*|`[^`]+?`)")
    pos = 0
    for m in pattern.finditer(text):
        if m.start() > pos:
            r = para.add_run(text[pos:m.start()])
            r.font.name = "Times New Roman"
            r.font.size = Pt(font_size)
            if base_bold:
                r.bold = True
            if base_italic:
                r.italic = True
        tok = m.group(0)
        if tok.startswith("**") and tok.endswith("**"):
            r = para.add_run(tok[2:-2])
            r.font.name = "Times New Roman"
            r.font.size = Pt(font_size)
            r.bold = True
            if base_italic:
                r.italic = True
        elif tok.startswith("*") and tok.endswith("*"):
            r = para.add_run(tok[1:-1])
            r.font.name = "Times New Roman"
            r.font.size = Pt(font_size)
            r.italic = True
            if base_bold:
                r.bold = True
        elif tok.startswith("`") and tok.endswith("`"):
            r = para.add_run(tok[1:-1])
            r.font.name = "Times New Roman"
            r.font.size = Pt(font_size)
            if base_bold:
                r.bold = True
        pos = m.end()
    if pos < len(text):
        r = para.add_run(text[pos:])
        r.font.name = "Times New Roman"
        r.font.size = Pt(font_size)
        if base_bold:
            r.bold = True
        if base_italic:
            r.italic = True


def convert_md_to_docx(md_path: Path, docx_path: Path, footer_title: str = ""):
    doc = Document()
    sec = doc.sections[0]
    sec.page_width = Cm(21.0)
    sec.page_height = Cm(29.7)
    sec.top_margin = Cm(2.0)
    sec.bottom_margin = Cm(2.0)
    sec.left_margin = Cm(3.0)
    sec.right_margin = Cm(2.0)

    normal = doc.styles["Normal"]
    normal.font.name = "Times New Roman"
    normal.font.size = Pt(12)
    normal.paragraph_format.space_after = Pt(4)
    normal.paragraph_format.line_spacing = 1.15

    if footer_title:
        fp = sec.footer.paragraphs[0]
        fp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        fr = fp.add_run(footer_title)
        fr.font.name = "Times New Roman"
        fr.font.size = Pt(10)
        fr.italic = True

    lines = md_path.read_text(encoding="utf-8").splitlines()
    i = 0
    while i < len(lines):
        line = lines[i].rstrip()
        if not line.strip() or line.strip() == "---":
            i += 1
            continue

        if line.strip().startswith("|") and i + 1 < len(lines) and re.match(r"^\|[\s:\-\|]+\|$", lines[i + 1].strip()):
            tbl_lines = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                tbl_lines.append(lines[i].strip())
                i += 1
            rows = []
            for idx_l, tl in enumerate(tbl_lines):
                if idx_l == 1:
                    continue
                rows.append([c.strip() for c in tl.strip("|").split("|")])
            ncols = len(rows[0])
            tbl = doc.add_table(rows=len(rows), cols=ncols)
            tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
            tbl.autofit = True
            set_table_borders(tbl)
            for ri, rdata in enumerate(rows):
                row = tbl.rows[ri]
                if ri == 0:
                    row._tr.get_or_add_trPr().append(OxmlElement("w:tblHeader"))
                for ci in range(min(ncols, len(rdata))):
                    cell = row.cells[ci]
                    set_cell_margins(cell)
                    if ri == 0:
                        set_cell_shading(cell, HEADER_FILL)
                    parts = rdata[ci].split("<br>")
                    p0 = cell.paragraphs[0]
                    p0.paragraph_format.space_after = Pt(2)
                    p0.paragraph_format.space_before = Pt(1)
                    add_formatted_runs(p0, parts[0].strip(), font_size=10.5, base_bold=(ri == 0))
                    for extra in parts[1:]:
                        pe = cell.add_paragraph()
                        pe.paragraph_format.space_after = Pt(2)
                        pe.paragraph_format.space_before = Pt(1)
                        add_formatted_runs(pe, extra.strip(), font_size=10.5, base_bold=(ri == 0))
            doc.add_paragraph().paragraph_format.space_after = Pt(2)
            continue

        if line.startswith("# "):
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_before = Pt(4)
            p.paragraph_format.space_after = Pt(8)
            r = p.add_run(line[2:].strip())
            r.font.name = "Times New Roman"
            r.font.size = Pt(14.5)
            r.bold = True
            r.font.color.rgb = DARK_BLUE
        elif line.startswith("## "):
            p = doc.add_paragraph()
            p.paragraph_format.space_before = Pt(10)
            p.paragraph_format.space_after = Pt(4)
            p.paragraph_format.keep_with_next = True
            r = p.add_run(line[3:].strip())
            r.font.name = "Times New Roman"
            r.font.size = Pt(13)
            r.bold = True
            r.font.color.rgb = DARK_BLUE
        elif line.startswith("### "):
            p = doc.add_paragraph()
            p.paragraph_format.space_before = Pt(7)
            p.paragraph_format.space_after = Pt(3)
            p.paragraph_format.keep_with_next = True
            r = p.add_run(line[4:].strip())
            r.font.name = "Times New Roman"
            r.font.size = Pt(12)
            r.bold = True
        elif re.match(r"^\s*- \[ \] ", line):
            p = doc.add_paragraph()
            p.paragraph_format.left_indent = Cm(0.6)
            add_formatted_runs(p, "☐  " + re.sub(r"^\s*- \[ \] ", "", line), font_size=12)
        elif re.match(r"^(\s*)[-*]\s+", line):
            m = re.match(r"^(\s*)[-*]\s+(.*)$", line)
            indent_lvl = len(m.group(1)) // 2
            p = doc.add_paragraph()
            p.paragraph_format.left_indent = Cm(0.6 + indent_lvl * 0.5)
            p.paragraph_format.first_line_indent = Cm(-0.35)
            add_formatted_runs(p, ("•  " if indent_lvl == 0 else "–  ") + m.group(2), font_size=12)
        elif re.match(r"^(\s*)\d+\.\s+", line):
            m = re.match(r"^(\s*)(\d+\.\s+)(.*)$", line)
            indent_lvl = len(m.group(1)) // 2
            p = doc.add_paragraph()
            p.paragraph_format.left_indent = Cm(0.6 + indent_lvl * 0.5)
            p.paragraph_format.first_line_indent = Cm(-0.45)
            add_formatted_runs(p, m.group(2) + m.group(3), font_size=12)
        else:
            p = doc.add_paragraph()
            add_formatted_runs(p, line.strip(), font_size=12)
        i += 1

    docx_path.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(docx_path))
    print(f"Created DOCX: {docx_path} ({docx_path.stat().st_size} bytes)")


def main():
    if len(sys.argv) < 3:
        print("Usage: python scripts/md_to_docx.py <input.md> <output.docx> [footer_title]")
        sys.exit(1)
    md_p = Path(sys.argv[1]).resolve()
    docx_p = Path(sys.argv[2]).resolve()
    footer = sys.argv[3] if len(sys.argv) >= 4 else ""
    convert_md_to_docx(md_p, docx_p, footer)


if __name__ == "__main__":
    main()
