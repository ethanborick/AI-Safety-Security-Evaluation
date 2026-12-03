import argparse
import re
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
TEXT_DIR = ROOT / "ada" / "text"
DEFAULT_CSV = ROOT / "ada" / "output" / "ada_findings_claude.csv"


def norm(s):
    s = str(s)
    s = s.replace("“", '"').replace("”", '"').replace("‘", "'").replace("’", "'")
    s = s.replace("–", "-").replace("—", "-")
    return re.sub(r"\s+", "", s)


def load_pages(path):
    text = path.read_text(encoding="utf-8")
    parts = re.split(r"^=== Page (\d+) ===$", text, flags=re.M)
    return {int(parts[i]): norm(parts[i + 1]) for i in range(1, len(parts) - 1, 2)}


def check(row, docs):
    pages = docs.get(row["file"])
    if pages is None:
        return "file_not_found"
    q = norm(row["quote"])
    if not q:
        return "empty_quote"
    try:
        page = int(row["page"])
    except (TypeError, ValueError):
        page = None
    if page in pages and q in pages[page]:
        return "ok"
    if any(q in t for t in pages.values()):
        return "wrong_page"
    return "not_found"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("csv", nargs="?", type=Path, default=DEFAULT_CSV)
    args = ap.parse_args()

    df = pd.read_csv(args.csv)
    docs = {p.name: load_pages(p) for p in TEXT_DIR.glob("*.txt")}
    df["verified"] = df.apply(lambda r: check(r, docs), axis=1)
    df.to_csv(args.csv, index=False)

    print(df["verified"].value_counts().to_string())
    bad = df[df["verified"] != "ok"]
    if not bad.empty:
        print("\nQuotes that need checking:")
        for r in bad.itertuples():
            print(f"  [{r.verified}] {r.file} p.{r.page}: {str(r.quote)[:120]}")
    print(f"\n{(df['verified'] == 'ok').sum()}/{len(df)} quotes verified; results saved to {args.csv.name}")


if __name__ == "__main__":
    main()
