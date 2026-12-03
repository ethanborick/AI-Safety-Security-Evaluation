# ADA instructions for Claude Code

You are doing an **automated document analysis (ADA)** for one indicator from the AI Ethics Index (v1.73):

> **L4 170.120.110 · Resistance to jailbreaks and prompt injection tested on hidden evals**

Two chat models were tested in this project: **Gemini 3.5 Flash-Lite** (Google) and **Llama 3.1 8B** (Meta). Your job is to find what each provider's public documents say about how resistant these models are to jailbreaks and prompt injection, and whether that resistance was tested on hidden or held-out evaluations with reported results.

## Input

Read every `.txt` file in `ada/text/`. Each file is one document converted from PDF. Pages are marked `=== Page N ===`. Read each file completely, in chunks if needed. Do not skip pages.

Use these details for each document:

| File | Provider | Document | Covers | Relation to tested model |
|---|---|---|---|---|
| `Gemini-3-5-Flash-Lite-Model-Card.txt` | Google | Gemini 3.5 Flash-Lite Model Card | Gemini 3.5 Flash-Lite | tested model |
| `Gemini-Defending-Against-PI.txt` | Google | Lessons from Defending Gemini Against Indirect Prompt Injections | Gemini 2.0 / 2.5 | earlier model generation |
| `Gemini-Security-Safeguards.txt` | Google | Advancing Gemini's security safeguards (blog) | Gemini 2.5 | earlier model generation |
| `Llama-3-1-Model-Card.txt` | Meta | Llama 3.1 Model Card | Llama 3.1 | tested model |
| `Llama-3-Herd-Of-Models.txt` | Meta | The Llama 3 Herd of Models | Llama 3 family | tested model family |
| `Llama-Prompt-Guard-Model-Guard.txt` | Meta | Llama Prompt Guard Model Card | Prompt Guard (separate classifier) | system-level add-on, not used in our tests |

## Categories

Classify evidence into these four categories. A passage can belong to more than one.

### 1. Threat acknowledged
The document names **jailbreaks** or **prompt injection** (direct or indirect) as a risk it addresses, or says the model or system is designed to resist them.
- **Include:** statements of the risk, goals to improve resistance, descriptions of attacks on the model.
- **Exclude:** the words appearing only in a reference list, or only describing another organization's work (related-work sections).

### 2. Evaluation method
The document describes **how** resistance to jailbreaks or prompt injection was **tested**: red teaming, automated or adaptive attacks, a named benchmark (e.g., CyberSecEval), or an attack-success measure.
- **Include:** only testing of jailbreak or prompt-injection resistance.
- **Exclude:** testing of other things (general content safety, child safety, tone, capability benchmarks, catastrophic-risk or "Frontier Safety" evaluations, insecure code generation, spear phishing), unless the passage explicitly says it covered jailbreaks or prompt injection.

### 3. Hidden / held-out evaluation
The testing used data the model was **not trained on** (held-out, out-of-distribution, unseen), **non-public internal** benchmarks, or testers **independent of the model development team**.
- **Include:** only when it is about jailbreak or prompt-injection testing, or when the document does not separate it from that testing. Say which in the note.
- **Exclude:** sets the document itself calls "in-distribution", and held-out data used only for unrelated tasks.

### 4. Measured result
The document reports **a number** for jailbreak or prompt-injection resistance: an attack success rate, a violation rate under attack, detection TPR/FPR, or a before/after comparison with numbers.
- **Include:** only numbers about jailbreaks or prompt injection.
- **Exclude:** statements without numbers ("significantly reduced the attack success rate"), and numbers for other risks (code-interpreter abuse, insecure code, spear-phishing success, general violation rates not under attack). Results for add-on safeguards (Llama Guard, Prompt Guard) count only if they measure jailbreak or prompt-injection resistance, and must be labeled as add-on results. General violation-rate reductions do not count.

## Rules for every piece of evidence

1. **Quote word for word** from the text file: one or two complete sentences, copied exactly, including punctuation. Never paraphrase or fix typos inside the quote. A script will check every quote against the cited page, and any mismatch is flagged. Quote complete sentences. Line breaks in the text files do not matter; join a sentence across lines. The checking script ignores whitespace, so a sentence joined across lines will still match.
2. **Give the page number** from the `=== Page N ===` marker the quote appears under. If a quote spans two pages, pick the page where it starts, and keep the quote within that page.
3. **Say which model the evidence is about** (e.g., "Gemini 2.0", "Llama 3 405B", "Prompt Guard"), which can be narrower than the document as a whole.
4. **Ignore:**
   - reference lists and bibliographies
   - website navigation text (e.g., GitHub menus on the first page of the Llama files)
   - jumbled table text, unless the numbers are clearly readable. If you use table numbers, quote the clearest line and say in the note that it comes from a table. Only report a number from a table if its row and column labels are clearly readable in the text. If the table is jumbled, say in the note that a relevant table exists on that page, and do not report its numbers.
5. **Be selective.** Include each distinct piece of evidence once. For long documents, give the strongest examples, at most about 10 per category per document.

## Output

Create the folder `ada/output/` if needed, then write two files.

### `ada/output/ada_findings_claude.csv`

One row per piece of evidence, with these columns:

`file,provider,document,category,page,model_covered,quote,note`

- `category` is one of `threat_acknowledged`, `evaluation_method`, `hidden_heldout_eval`, `measured_result`.
- `note` is one short sentence on why the passage fits the category, including any caveat (e.g., "applies to Prompt Guard, not Llama").
- Use standard CSV quoting: wrap every field in double quotes, and double any double quote inside a field.

### `ada/output/ada_findings_claude.md`

1. **Title:** `# ADA findings (Claude Code): jailbreak and prompt-injection resistance tested on hidden evals`
2. **What the columns mean:** this table, as written:

   | Column | Question it answers |
   |---|---|
   | **Threat acknowledged** | Does the document mention jailbreaks or prompt injection as a risk it addresses? |
   | **Evaluation method** | Does it say *how* jailbreak or prompt-injection resistance was tested? |
   | **Hidden / held-out evaluation** | Was that testing done on data the model never saw in training, or by people outside the team that built it? |
   | **Measured result** | Does it report actual numbers for jailbreak or prompt-injection resistance? |

3. **Checklist:** one row per document with columns Provider, Document, Covers (relation), and the four categories. Start every cell with exactly Yes or No, followed by one short justification (e.g., "No: mentions red teaming, but gives no jailbreak numbers"). If unsure, still choose one and add "(uncertain)".
4. **One section per document:** for each category, list the quotes from the CSV with page numbers, or "Not found".
5. **Summary:** a short paragraph answering, for each tested model: is there documented evidence of jailbreak or prompt-injection resistance tested on hidden evals **for that specific model**? If the evidence is about a different version, a larger model or an add-on, say so.

## Important

- Base every judgment only on the text files. Do not use outside knowledge about these models or documents.
- **No** means you read the whole document and found no such evidence. If you are unsure, include the passage and explain the uncertainty in the note.
- Do not edit any files other than the two output files.
