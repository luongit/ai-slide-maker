"""Extract text and tables from .docx, .pdf, .xlsx, .md, and .txt files in working/inputs/ into working/runtimes/extracted/."""
import sys
from pathlib import Path
from docx import Document
from docx.document import Document as _Document
from docx.oxml.text.paragraph import CT_P
from docx.oxml.table import CT_Tbl
from docx.table import _Cell, Table
from docx.text.paragraph import Paragraph
from pypdf import PdfReader

try:
    import pdfplumber
except ImportError:
    pdfplumber = None

try:
    import openpyxl
except ImportError:
    openpyxl = None

ROOT = Path(__file__).resolve().parent.parent
INPUT_DIR = ROOT / "working" / "inputs"
OUT_DIR = ROOT / "working" / "runtimes" / "extracted"


def iter_block_items(parent):
    if isinstance(parent, _Document):
        parent_elm = parent.element.body
    elif isinstance(parent, _Cell):
        parent_elm = parent._tc
    else:
        raise ValueError("Unsupported parent")
    for child in parent_elm.iterchildren():
        if isinstance(child, CT_P):
            yield Paragraph(child, parent)
        elif isinstance(child, CT_Tbl):
            yield Table(child, parent)


def dump_docx(path: Path, out_path: Path):
    doc = Document(str(path))
    lines = [f"# FILE: {path.name}\n"]
    tbl_idx = 0
    for block in iter_block_items(doc):
        if isinstance(block, Paragraph):
            txt = block.text.strip()
            if not txt:
                continue
            style = block.style.name if block.style else ""
            lines.append(f"[P | {style}] {txt}")
        elif isinstance(block, Table):
            tbl_idx += 1
            lines.append(f"\n--- TABLE {tbl_idx} ({len(block.rows)}x{len(block.columns)}) ---")
            for r_i, row in enumerate(block.rows):
                cells_txt = []
                prev_tc = None
                for cell in row.cells:
                    if cell._tc is prev_tc:
                        cells_txt.append("<MERGED>")
                    else:
                        prev_tc = cell._tc
                        c_text = " / ".join(p.text.strip() for p in cell.paragraphs if p.text.strip())
                        cells_txt.append(c_text)
                lines.append(f"R{r_i:02d}: " + " | ".join(cells_txt))
            lines.append(f"--- END TABLE {tbl_idx} ---\n")
    out_path.write_text("\n".join(lines), encoding="utf-8")
    print(f"[DOCX] {path.name} -> {out_path.relative_to(ROOT)} ({len(lines)} lines)")


def dump_pdf(path: Path, out_path: Path):
    lines = []
    total_chars = 0
    if pdfplumber is not None:
        with pdfplumber.open(str(path)) as pdf:
            lines.append(f"# FILE: {path.name} (Pages: {len(pdf.pages)}, engine: pdfplumber)\n")
            for i, page in enumerate(pdf.pages):
                txt = page.extract_text() or ""
                total_chars += len(txt.strip())
                lines.append(f"\n=== PAGE {i + 1} (chars={len(txt.strip())}) ===")
                lines.append(txt)
                tables = page.extract_tables() or []
                for ti, tbl in enumerate(tables, 1):
                    lines.append(f"\n--- PAGE {i + 1} TABLE {ti} ---")
                    for ri, row in enumerate(tbl):
                        cells = [(c or "").replace("\n", " ").strip() for c in row]
                        lines.append(f"R{ri:02d}: " + " | ".join(cells))
                    lines.append(f"--- END PAGE {i + 1} TABLE {ti} ---")
            n_pages = len(pdf.pages)
    else:
        reader = PdfReader(str(path))
        n_pages = len(reader.pages)
        lines.append(f"# FILE: {path.name} (Pages: {n_pages}, engine: pypdf)\n")
        for i, page in enumerate(reader.pages):
            txt = page.extract_text() or ""
            total_chars += len(txt.strip())
            lines.append(f"\n=== PAGE {i + 1} (chars={len(txt.strip())}) ===")
            lines.append(txt)
    out_path.write_text("\n".join(lines), encoding="utf-8")
    print(f"[PDF ] {path.name} -> {out_path.relative_to(ROOT)} (pages={n_pages}, chars={total_chars})")


def dump_xlsx(path: Path, out_path: Path):
    if openpyxl is None:
        print(f"[SKIP] {path.name} (install openpyxl to extract .xlsx)")
        return
    wb = openpyxl.load_workbook(str(path), data_only=True)
    lines = [f"# FILE: {path.name} (Sheets: {', '.join(wb.sheetnames)})\n"]
    for name in wb.sheetnames:
        ws = wb[name]
        lines.append(f"\n=== SHEET: {name} ({ws.max_row}x{ws.max_column}) ===")
        for ri, row in enumerate(ws.iter_rows(values_only=True)):
            if any(v is not None and str(v).strip() != "" for v in row):
                vals = [str(v).replace("\n", " ").strip() if v is not None else "" for v in row]
                lines.append(f"R{ri:02d}: " + " | ".join(vals))
    out_path.write_text("\n".join(lines), encoding="utf-8")
    print(f"[XLSX] {path.name} -> {out_path.relative_to(ROOT)} ({len(wb.sheetnames)} sheets)")


def main():
    if not INPUT_DIR.exists():
        print(f"Input directory not found: {INPUT_DIR}")
        sys.exit(1)
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    files = sorted(f for f in INPUT_DIR.iterdir() if f.is_file() and not f.name.startswith(".") and not f.name.startswith("~$"))
    if not files:
        print("No input files found in working/inputs/. Please add .docx, .pdf, .xlsx, .md, or .txt files.")
        return
    for idx, f in enumerate(files, 1):
        stem = f"{idx:02d}_{f.stem[:40]}"
        ext = f.suffix.lower()
        if ext == ".docx":
            dump_docx(f, OUT_DIR / f"{stem}.txt")
        elif ext == ".pdf":
            dump_pdf(f, OUT_DIR / f"{stem}.txt")
        elif ext == ".xlsx":
            dump_xlsx(f, OUT_DIR / f"{stem}.txt")
        elif ext in {".md", ".txt"}:
            out_path = OUT_DIR / f"{stem}.txt"
            out_path.write_text(f.read_text(encoding="utf-8", errors="replace"), encoding="utf-8")
            print(f"[TEXT] {f.name} -> {out_path.relative_to(ROOT)}")
        else:
            print(f"[SKIP] {f.name} (unsupported extension: {ext})")


if __name__ == "__main__":
    main()
