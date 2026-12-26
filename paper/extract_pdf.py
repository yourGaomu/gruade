from pathlib import Path
import sys
from pypdf import PdfReader

pdf = next(Path.cwd().glob("Advanced Materials*.pdf"))
reader = PdfReader(str(pdf))
text = ("\n\n".join(
    f"===== PAGE {i + 1} =====\n{page.extract_text() or ''}"
    for i, page in enumerate(reader.pages)
))
out = Path.cwd() / "paper_extracted.txt"
out.write_text(text, encoding="utf-8")
print(f"pages={len(reader.pages)}; chars={len(text)}; output={out}")
