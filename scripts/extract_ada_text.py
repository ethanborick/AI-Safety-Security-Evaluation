import logging
import re
from collections import Counter
from pathlib import Path

import pdfplumber

logging.getLogger("pdfminer").setLevel(logging.ERROR)

ROOT = Path(__file__).resolve().parents[1]
DOC_DIR = ROOT / "ada" / "documents"
TEXT_DIR = ROOT / "ada" / "text"


def extract(path):
    with pdfplumber.open(path) as pdf:
        pages = [(p.extract_text(x_tolerance=1.5) or "") for p in pdf.pages]
    counts = Counter(ln.strip() for page in pages for ln in set(page.splitlines()) if ln.strip())
    boilerplate = {ln for ln, c in counts.items() if len(pages) >= 4 and c >= 0.5 * len(pages)}
    cleaned = []
    for text in pages:
        lines = [ln for ln in text.splitlines()
                 if ln.strip() and ln.strip() not in boilerplate and not re.fullmatch(r"\s*\d{1,3}\s*", ln)]
        joined = re.sub(r"(\w)-\n(\w)", r"\1\2", "\n".join(lines))
        cleaned.append(joined.strip())
    return cleaned


def main():
    TEXT_DIR.mkdir(parents=True, exist_ok=True)
    pdfs = sorted(DOC_DIR.glob("*.pdf"))
    if not pdfs:
        raise SystemExit(f"No PDFs found in {DOC_DIR}")
    for pdf in pdfs:
        pages = extract(pdf)
        out = TEXT_DIR / f"{pdf.stem}.txt"
        body = "\n\n".join(f"=== Page {i} ===\n{text}" for i, text in enumerate(pages, 1))
        out.write_text(f"Source: {pdf.name}\nPages: {len(pages)}\n\n{body}\n", encoding="utf-8")
        empty = sum(1 for t in pages if not t)
        note = f" ({empty} empty pages)" if empty else ""
        print(f"{pdf.name}: {len(pages)} pages -> {out.relative_to(ROOT)}{note}")


if __name__ == "__main__":
    main()
