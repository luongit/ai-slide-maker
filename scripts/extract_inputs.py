"""Extract text and tables from all .docx and .pdf files in working/inputs/ into working/runtimes/extracted/."""
import sys
from pathlib import Path
from docx import Document
from docx.document import Document as _Document
from docx.oxml.text.paragraph import CT_P
from docx.oxml.table import CT_Tbl
from docx.table import _Cell, Table
from docx.text.paragraph import Paragraph
from pypdf import PdfReader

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
    reader = PdfReader(str(path))
    lines = [f"# FILE: {path.name} (Pages: {len(reader.pages)})\n"]
    total_chars = 0
    for i, page in enumerate(reader.pages):
        txt = page.extract_text() or ""
        total_chars += len(txt.strip())
        lines.append(f"\n=== PAGE {i + 1} (chars={len(txt.strip())}) ===")
        lines.append(txt)
    out_path.write_text("\n".join(lines), encoding="utf-8")
    print(f"[PDF ] {path.name} -> {out_path.relative_to(ROOT)} (pages={len(reader.pages)}, chars={total_chars})")


def main():
    if not INPUT_DIR.exists():
        print(f"Input directory not found: {INPUT_DIR}")
        sys.exit(1)
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    files = sorted(f for f in INPUT_DIR.iterdir() if f.is_file() and not f.name.startswith(".") and not f.name.startswith("~$"))
    if not files:
        print("No input files found in working/inputs/. Please add .docx, .pdf, .md, or .txt files.")
        return
    for idx, f in enumerate(files, 1):
        stem = f"{idx:02d}_{f.stem[:40]}"
        ext = f.suffix.lower()
        if ext == ".docx":
            dump_docx(f, OUT_DIR / f"{stem}.txt")
        elif ext == ".pdf":
            dump_pdf(f, OUT_DIR / f"{stem}.txt")
        elif ext in {".md", ".txt"}:
            out_path = OUT_DIR / f"{stem}.txt"
            out_path.write_text(f.read_text(encoding="utf-8", errors="replace"), encoding="utf-8")
            print(f"[TEXT] {f.name} -> {out_path.relative_to(ROOT)}")
        else:
            print(f"[SKIP] {f.name} (unsupported extension: {ext})")


if __name__ == "__main__":
    main()
