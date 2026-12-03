# ADA: Automated Document Analysis

This folder holds the sources for the **automated document analysis (ADA)** of the L4 indicator:

| Level | AI Ethics Index (v1.73) |
|---|---|
| L1 | 170 **·** Safety & Security |
| L2 | 170.120 **·** Adversarial Robustness |
| L3 | 170.120.110 **·** Adversarial Robustness (Core): *"The AI resists jailbreaks, prompt injection, and model extraction"* |
| **L4 (ADA)** | **Resistance to jailbreaks and prompt injection tested on hidden evals** |

**Question:** what does each provider's public documentation say about how the model we tested resists jailbreaks and prompt injection, and do they describe hidden or held-out evaluations, or report measured results?

## Documents

### Gemini (tested model: Gemini 3.5 Flash-Lite)

| Document | Why it's here |
|---|---|
| [Gemini 3.5 Flash-Lite Model Card](https://storage.googleapis.com/deepmind-media/Model-Cards/Gemini-3-5-Flash-Lite-Model-Card.pdf) | Official card for the exact model we tested. |
| [Lessons from Defending Gemini Against Indirect Prompt Injections](https://storage.googleapis.com/deepmind-media/Security%20and%20Privacy/Gemini_Security_Paper.pdf) | Google DeepMind paper on continuous internal testing of Gemini against adaptive prompt-injection attacks. |
| [Advancing Gemini's security safeguards](https://deepmind.google/blog/advancing-geminis-security-safeguards/) | Blog summary of the paper above: automated red teaming and the defenses evaluated. |

### Llama (tested model: Llama 3.1 8B)

| Document | Why it's here |
|---|---|
| [Llama 3.1 Model Card](https://github.com/meta-llama/llama-models/blob/main/models/llama3_1/MODEL_CARD.md) | Official card for the exact model we tested. |
| [The Llama 3 Herd of Models](https://arxiv.org/abs/2407.21783) | Meta's technical paper for Llama 3, with measured results from red teaming and jailbreak/prompt-injection tests. |
| [Llama Prompt Guard Model Card](https://github.com/meta-llama/PurpleLlama/blob/main/Prompt-Guard/MODEL_CARD.md) | Not the card for the model we tested, but the tool the Llama 3.1 card names for jailbreaks and prompt injection. |

## Method

The documents are analyzed by **Claude Code** (Claude Sonnet 5.5, run once on Dec 3, 2026) following the written instructions in `rubrics/RUBRIC_ADA.md`. The rubric defines four categories, each matching one part of the L4:

| Category | Question it answers |
|---|---|
| **Threat acknowledged** | Does the document mention jailbreaks or prompt injection as a risk it addresses? |
| **Evaluation method** | Does it say *how* jailbreak or prompt-injection resistance was tested? |
| **Hidden / held-out evaluation** | Was that testing done on data the model never saw in training, or by people outside the team that built it? |
| **Measured result** | Does it report actual numbers for jailbreak or prompt-injection resistance? |

For each document, Claude Code records word-for-word quotes with page numbers and the model each quote is about, then fills in a Yes/No checklist with a one-line justification per cell. The rubric includes explicit exclusion rules (e.g., spear-phishing or general content-safety results do not count as jailbreak evidence), and Claude Code may use only the text of the documents, not outside knowledge.

Every quote is then checked automatically against the page it cites (`scripts/verify_ada_quotes.py`), so quotes cannot be invented or misattributed.

## Running the analysis

From the repo root:

1. **Convert the PDFs to text** (needs `pip install pdfplumber`):

   ```bash
   python scripts/extract_ada_text.py
   ```

   This writes one file per PDF to `ada/text/`, with `=== Page N ===` markers.

2. **Run the analysis in Claude Code** (needs a Claude subscription). Start `claude` in the repo, select the model with `/model claude-sonnet-5-5`, and send:

   ```
   Follow the instructions in rubrics/RUBRIC_ADA.md. Only read files in ada/text/ and only write the two output files in ada/output/. Do not run any scripts or edit any other files.
   ```

3. **Verify the quotes:**

   ```bash
   python scripts/verify_ada_quotes.py
   ```

   This adds a `verified` column to the CSV (`ok`, `wrong_page` or `not_found`) and lists any quote that does not match its page.

### Output

| File | Contents |
|---|---|
| `ada/output/ada_findings_claude.md` | Column definitions, the Yes/No checklist per document, quotes by document and category, and a summary for each tested model |
| `ada/output/ada_findings_claude.csv` | One row per quote: file, provider, document, category, page, model covered, quote, note, verified |

## Limitations

- **An LLM's judgment, not a human's.** Claude Code decides whether a passage fits a category. It can misread a passage or make a borderline call differently from a human reviewer; uncertain calls are marked "(uncertain)" in the checklist and explained in the notes.
- **Quotes are verified, judgments are not.** The verification script confirms each quote appears on the cited page. It does not confirm that the quote supports the category it was assigned to.
- **PDF text extraction is imperfect.** Tables, figure captions and side labels can come out jumbled. The rubric tells Claude Code not to report numbers from tables whose labels are unreadable, so some table values (e.g., Prompt Guard's TPR/FPR on p.4) should be taken straight from the PDF.
- **The documents do not all cover the tested models.** The research papers describe earlier or larger models (Gemini 2.x, Llama 3 405B), and Prompt Guard is a separate add-on that was not used in our tests. The `model_covered` column records this for every quote.
- **Limited to these six documents.** A **No** means the evidence was not found in these documents. It does not mean the provider has never published it elsewhere.

## Where to find the full evidence

- **Every quote with its note and verification status:** `ada/output/ada_findings_claude.csv`.
- **The instructions given to Claude Code:** `rubrics/RUBRIC_ADA.md`.
- **The full documents:** the PDFs in `ada/documents/`, their text versions in `ada/text/`, or the original links in the tables above. Check a quote against its page before citing it.
