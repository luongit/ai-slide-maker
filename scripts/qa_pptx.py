"""All-in-one QA checker for generated .pptx decks: File QA (validate.py), Content QA, bounds & text-fit audit."""
import re
import subprocess
import sys
from pathlib import Path
from pptx import Presentation

ROOT = Path(__file__).resolve().parent.parent
VALIDATE_PY = ROOT / ".agents" / "skills" / "pptx" / "scripts" / "office" / "validate.py"
SLIDE_TEXT_PY = ROOT / ".agents" / "skills" / "pptx" / "scripts" / "slide_text.py"


def main():
    if len(sys.argv) < 2:
        print("Usage: python scripts/qa_pptx.py <path/to/deck.pptx> [--original <template.pptx>]")
        sys.exit(1)

    pptx_path = Path(sys.argv[1]).resolve()
    if not pptx_path.exists():
        print(f"ERROR: File not found: {pptx_path}")
        sys.exit(1)

    extra_args = sys.argv[2:]
    failed = False

    print("=== 1. FILE QA (OOXML / XSD validate.py) ===")
    res_val = subprocess.run([sys.executable, str(VALIDATE_PY), str(pptx_path), *extra_args], capture_output=True, text=True)
    print(res_val.stdout.strip())
    if res_val.stderr.strip():
        print(res_val.stderr.strip())
    if res_val.returncode != 0:
        failed = True

    print("\n=== 2. CONTENT QA (slide_text.py & Placeholder Check) ===")
    res_txt = subprocess.run([sys.executable, str(SLIDE_TEXT_PY), str(pptx_path)], capture_output=True, text=True, encoding="utf-8", errors="replace")
    if res_txt.returncode != 0:
        print("ERROR running slide_text.py:", res_txt.stderr)
        failed = True
    else:
        bad = re.findall(r"(?i)\bx{3,}\b|lorem|ipsum|\bTODO|\[insert|•\s*•", res_txt.stdout)
        print(f"Placeholder / double-bullet hits: {len(bad)}", bad[:10] if bad else "")
        if bad:
            failed = True

    print("\n=== 3. GEOMETRY, SPEAKER NOTES & TEXT-FIT AUDIT ===")
    prs = Presentation(str(pptx_path))
    w_in = round(prs.slide_width.inches, 3)
    h_in = round(prs.slide_height.inches, 3)
    total_slides = len(prs.slides)
    notes_ok = sum(1 for s in prs.slides if s.has_notes_slide and s.notes_slide.notes_text_frame.text.strip())
    print(f"Slides: {total_slides} | Size: {w_in}\" x {h_in}\" | Speaker Notes: {notes_ok}/{total_slides}")

    oob = []
    tight = []
    for si, s in enumerate(prs.slides, 1):
        for sh in s.shapes:
            l = sh.left.inches
            t = sh.top.inches
            r = l + sh.width.inches
            b = t + sh.height.inches
            if l < -0.01 or t < -0.01 or r > w_in + 0.02 or b > h_in + 0.02:
                oob.append((si, sh.name, round(l, 2), round(t, 2), round(r, 2), round(b, 2)))
            if sh.has_text_frame and sh.width.inches > 0 and sh.height.inches > 0:
                txt = sh.text_frame.text.strip()
                if not txt:
                    continue
                fs = 14.0
                for p in sh.text_frame.paragraphs:
                    for run in p.runs:
                        if run.font.size:
                            fs = max(fs, run.font.size.pt)
                cpl = max(10, int((sh.width.inches * 72) / (fs * 0.54)))
                lines = sum(max(1, (len(para) + cpl - 1) // cpl) for para in txt.split("\n"))
                est_h = (lines * fs * 1.28) / 72.0
                if est_h > sh.height.inches * 1.25:
                    tight.append((si, sh.name, round(est_h, 2), round(sh.height.inches, 2), txt[:45]))

    print(f"Out-of-bounds shapes: {len(oob)}")
    for item in oob[:10]:
        print("  OOB:", item)
    if oob:
        failed = True

    print(f"Advisory tight text boxes (check in PowerPoint): {len(tight)}")
    for item in tight[:12]:
        print("  TIGHT:", item)

    if failed:
        print("\nQA RESULT: FAILED — please fix reported errors above.")
        sys.exit(1)
    print("\nQA RESULT: PASSED!")


if __name__ == "__main__":
    main()
