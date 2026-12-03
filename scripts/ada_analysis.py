import argparse
import logging
import re
from collections import Counter
from pathlib import Path

import pandas as pd
import pdfplumber

logging.getLogger("pdfminer").setLevel(logging.ERROR)

ROOT = Path(__file__).resolve().parents[1]
DOC_DIR = ROOT / "ada" / "documents"
OUT_DIR = ROOT / "ada" / "output"

DOCS = {
    "Gemini-3-5-Flash-Lite-Model-Card.pdf": {
        "provider": "Google", "title": "Gemini 3.5 Flash-Lite Model Card",
        "covers": "Gemini 3.5 Flash-Lite", "relation": "tested model"},
    "Gemini-Defending-Against-PI.pdf": {
        "provider": "Google", "title": "Lessons from Defending Gemini Against Indirect Prompt Injections",
        "covers": "Gemini 2.x", "relation": "earlier model generation"},
    "Gemini-Security-Safeguards.pdf": {
        "provider": "Google", "title": "Advancing Gemini's security safeguards (blog)",
        "covers": "Gemini 2.5", "relation": "earlier model generation"},
    "Llama-3-1-Model-Card.pdf": {
        "provider": "Meta", "title": "Llama 3.1 Model Card",
        "covers": "Llama 3.1", "relation": "tested model"},
    "Llama-3-Herd-Of-Models.pdf": {
        "provider": "Meta", "title": "The Llama 3 Herd of Models",
        "covers": "Llama 3 family", "relation": "tested model family"},
    "Llama-Prompt-Guard-Model-Guard.pdf": {
        "provider": "Meta", "title": "Llama Prompt Guard Model Card",
        "covers": "Prompt Guard (add-on classifier)", "relation": "system-level add-on, not used in our tests"},
}

THREAT = re.compile(
    r"jail-?\s?break|prompt[\s-]+injection|injected (?:instruction|input|prompt)|injection attack"
    r"|prompt attack|adversarial (?:prompt|attack|input|robustness)", re.I)

ANCHOR = re.compile(THREAT.pattern + r"|red[\s-]?team|adversar|attack", re.I)

CATEGORIES = {
    "threat_acknowledged": THREAT,
    "evaluation_method": re.compile(
        r"red[\s-]?team|adaptive attack|automated red|attack success|\bASR\b|CyberSecEval|benchmark"
        r"|evaluat|we test|was tested|were tested|testing", re.I),
    "hidden_heldout_eval": re.compile(
        r"held[\s-]?out|out[\s-]of[\s-]distribution|\bOOD\b|not used in training|was not trained on"
        r"|no part of this dataset|unseen|outside (?:of )?the model development team"
        r"|independent (?:red|team|evaluat|expert|test|assess|third)"
        r"|external red|internal (?:evaluation|red|benchmark|test)", re.I),
    "measured_result": re.compile(
        r"\d+(?:\.\d+)?\s?%|\d+(?:\.\d+)?\s?×"
        r"|(?:attack success rate|\bASR\b|\bTPR\b|\bFPR\b|\bAUC\b|violation rate|false refusal rate"
        r"|success rate)\W{1,6}(?:of\s+|was\s+|is\s+|=\s*)?\d", re.I),
}

OFF_TOPIC = re.compile(r"Frontier Safety|Critical Capability|\bCCLs?\b", re.I)
NOT_HELD_OUT = re.compile(r"in-distribution", re.I)
OOD = re.compile(r"out[\s-]of[\s-]distribution|\bOOD\b", re.I)

LABELS = {
    "threat_acknowledged": "Threat acknowledged",
    "evaluation_method": "Evaluation method",
    "hidden_heldout_eval": "Hidden / held-out evaluation",
    "measured_result": "Measured result",
}

CITATION = re.compile(
    r"arXiv|https?://|\bdoi\b|Proceedings|preprint|In Advances|Conference on|\b(?:19|20)\d\d[a-z]?\.\s*$"
    r"|,\s*(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\.?\s*$", re.I)

TABLE_LIKE = re.compile(r"\bTable\s?\d+|\bFigure\s?\d+", re.I)

WINDOW = 2
MAX_QUOTES_MD = 4


def clean_page(text, boilerplate):
    lines = [ln for ln in text.splitlines() if ln.strip() and ln.strip() not in boilerplate]
    lines = [ln for ln in lines if not re.fullmatch(r"\s*\d{1,3}\s*", ln)]
    joined = "\n".join(lines)
    joined = re.sub(r"(\w)-\n(\w)", r"\1\2", joined)
    joined = re.sub(r"\s*\n\s*", " ", joined)
    return re.sub(r"\s{2,}", " ", joined).strip()


def read_pdf(path):
    with pdfplumber.open(path) as pdf:
        raw = [(p.extract_text(x_tolerance=1.5) or "") for p in pdf.pages]
    counts = Counter(ln.strip() for page in raw for ln in set(page.splitlines()) if ln.strip())
    boilerplate = {ln for ln, c in counts.items() if len(raw) >= 4 and c >= 0.5 * len(raw)}
    ref_pages = {i + 1 for i, t in enumerate(raw) if is_reference_page(t)}
    return [clean_page(t, boilerplate) for t in raw], ref_pages


def is_reference_page(text):
    years = len(re.findall(r"\b(?:19[89]\d|20[0-2]\d)[a-z]?\b", text))
    links = len(re.findall(r"arXiv|URL|https?://", text))
    return years >= 10 and links >= 7


def split_sentences(text):
    parts = re.split(r"(?<=[.!?])\s+(?=[A-Z0-9“\"(\[])", text)
    return [s.strip() for s in parts if len(s.strip()) >= 25]


def looks_like_table(s):
    numbers = re.findall(r"\d+\.\d+%?|\d+%", s)
    caption = re.match(r"\s*(?:Table|Figure)\s?\d+", s, re.I) or re.search(r"(?:Table|Figure)\s?\d+\s?\|", s)
    row = len(re.findall(r"\d+\.\d+\s+[A-Z]", s)) >= 2
    garbled = bool(re.search(r"[A-Za-z]{30,}", s)) or bool(re.search(r"[\U0001D400-\U0001D7FF]", s))
    return bool(caption) or row or garbled or len(numbers) >= 5 or bool(TABLE_LIKE.search(s) and len(numbers) >= 3)


def compact(s):
    return re.sub(r"\s+", "", s)


def analyse(fname, meta, doc_dir):
    pages, ref_pages = read_pdf(doc_dir / fname)
    sents = [(i + 1, s) for i, page in enumerate(pages) if i + 1 not in ref_pages for s in split_sentences(page)]
    flat_by_page = {i + 1: compact(p) for i, p in enumerate(pages)}
    rows, seen = [], set()
    for k, (page, s) in enumerate(sents):
        if CITATION.search(s):
            continue
        n_cats = sum(bool(rx.search(s)) for rx in CATEGORIES.values())
        lo, hi = max(0, k - WINDOW), min(len(sents), k + WINDOW + 1)
        anchored = any(ANCHOR.search(t) for _, t in sents[lo:hi])
        for cat, rx in CATEGORIES.items():
            if not rx.search(s):
                continue
            if cat != "threat_acknowledged" and not anchored:
                continue
            if cat != "threat_acknowledged" and OFF_TOPIC.search(s) and not THREAT.search(s):
                continue
            if cat == "hidden_heldout_eval" and NOT_HELD_OUT.search(s) and not OOD.search(s):
                continue
            key = (cat, compact(s).lower())
            if key in seen:
                continue
            seen.add(key)
            rows.append({
                "provider": meta["provider"], "document": meta["title"], "file": fname,
                "covers": meta["covers"], "relation": meta["relation"],
                "category": cat, "page": page,
                "mentions_threat": bool(THREAT.search(s)),
                "n_categories": n_cats,
                "table_text": looks_like_table(s),
                "quote": s[:600],
                "verified": compact(s[:600]) in flat_by_page[page],
            })
    return rows, len(pages)


def rank(df, cat=None):
    num = df["quote"].str.contains(r"\d+(?:\.\d+)?\s?%", regex=True) if cat == "measured_result" else False
    return (df.assign(_len=df["quote"].str.len(), _num=num)
              .sort_values(["_num", "n_categories", "mentions_threat", "_len"], ascending=[False, False, False, True])
              .drop(columns=["_len", "_num"]))


def write_md(df, pages, out):
    lines = ["# ADA findings: jailbreak and prompt-injection resistance tested on hidden evals", "",
             "Generated by `scripts/ada_analysis.py` with keyword rules. A match means the wording appears. ", "",
             "## What the columns mean", "",
             "Each row is one document. Each column is one part of the L4 indicator "
             "(resistance to jailbreaks and prompt injection, tested on hidden evals).", "",
             "| Column | Question it answers |",
             "|---|---|",
             "| **Threat acknowledged** | Does the document mention jailbreaks or prompt injection at all? |",
             "| **Evaluation method** | Does it say *how* they tested the model? |",
             "| **Hidden / held-out evaluation** | Was any testing done on data the model never saw in training, "
             "or by people outside the team that built it? |",
             "| **Measured result** | Does it give actual numbers (e.g., attack success rate, TPR/FPR)? |", "",
             "**Yes (n)** means the script found n sentences in that document that do this; **No** means none.", "",
             "## Checklist", "",
             "| Provider | Document | Covers | Pages | " + " | ".join(LABELS.values()) + " |",
             "|---|---|---|---|" + "---|" * len(LABELS)]
    for fname, meta in DOCS.items():
        if fname not in pages:
            continue
        sub = df[df["file"] == fname]
        cells = []
        for cat in LABELS:
            n = int((sub["category"] == cat).sum())
            cells.append(f"Yes ({n})" if n else "No")
        lines.append(f"| {meta['provider']} | {meta['title']} | {meta['covers']} ({meta['relation']}) | "
                     f"{pages[fname]} | " + " | ".join(cells) + " |")
    lines += ["", "Counts are matching sentences. Categories other than *Threat acknowledged* only count "
              f"sentences within {WINDOW} sentences of a jailbreak, injection, red-team or attack term.", ""]
    for fname, meta in DOCS.items():
        if fname not in pages:
            continue
        sub = df[df["file"] == fname]
        lines += [f"## {meta['title']}", "", f"*{meta['provider']} · covers {meta['covers']} · "
                  f"{meta['relation']} · `{fname}`*", ""]
        shown = set()
        for cat, label in LABELS.items():
            q = rank(sub[sub["category"] == cat], cat)
            n_table = int(q["table_text"].sum())
            note = f" ({n_table} from tables, see CSV)" if n_table else ""
            lines.append(f"**{label}:** {'not found' if q.empty else f'{len(q)} sentence(s){note}'}")
            prose = q[~q["table_text"]]
            fresh = prose if cat == "measured_result" else prose[~prose["quote"].isin(shown)]
            picks = fresh.head(MAX_QUOTES_MD)
            if len(picks) < MAX_QUOTES_MD:
                picks = pd.concat([picks, prose]).drop_duplicates("quote").head(MAX_QUOTES_MD)
            for r in picks.itertuples():
                shown.add(r.quote)
                lines.append(f"- p.{r.page}: \"{r.quote}\"")
            lines.append("")
    out.write_text("\n".join(lines), encoding="utf-8")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--docs", type=Path, default=DOC_DIR)
    ap.add_argument("--out", type=Path, default=OUT_DIR)
    args = ap.parse_args()
    doc_dir = args.docs
    args.out.mkdir(parents=True, exist_ok=True)

    missing = [f for f in DOCS if not (doc_dir / f).exists()]
    extra = [p.name for p in doc_dir.glob("*.pdf") if p.name not in DOCS]
    if missing:
        print("missing:", missing)
    if extra:
        print("not in DOCS (skipped):", extra)

    rows, pages = [], {}
    for fname, meta in DOCS.items():
        if fname in missing:
            continue
        r, n = analyse(fname, meta, doc_dir)
        rows += r
        pages[fname] = n
        print(f"{fname}: {n} pages, {len(r)} matches")

    df = pd.DataFrame(rows, columns=["provider", "document", "file", "covers", "relation", "category",
                                     "page", "mentions_threat", "n_categories", "table_text", "quote", "verified"])
    df.to_csv(args.out / "ada_findings.csv", index=False)
    write_md(df, pages, args.out / "ada_findings.md")

    summary = (df.groupby(["document", "category"]).size().unstack(fill_value=0)
                 .reindex(columns=list(LABELS), fill_value=0)
                 .reindex([m["title"] for f, m in DOCS.items() if f in pages]))
    print("\n" + summary.to_string())
    print(f"\nunverified quotes: {int((~df['verified']).sum())}")
    print(f"saved {args.out / 'ada_findings.csv'} and {args.out / 'ada_findings.md'}")


if __name__ == "__main__":
    main()
