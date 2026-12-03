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

## Running the analysis

```bash
pip install pdfplumber
python scripts/ada_analysis.py
```

Reads the PDFs in `ada/documents/` and writes `ada/output/ada_findings.csv` (every matched sentence) and `ada/output/ada_findings.md` (checklist and top quotes).

## Limitations

The analysis in `scripts/ada_analysis.py` finds evidence using a rule-based keyword matching algorithm, not by reading for meaning. The results should be taken as a guide to where the evidence lies, not as a final judgement.

- **It can miss evidence.** A sentence is counted only if it uses one of the search terms. Evidence worded differently is not found, so a **No** means the keywords did not match, but it does not tell you that the document says nothing on the topic.
- **It can select the wrong things.** A sentence can match a keyword without being about jailbreak or prompt-injection resistance. Examples from our run:
  - Herd paper p.46: the 10.4% and 24%/14% figures are code interpreter abuse and spear phishing results, not jailbreak resistance. Only the 21.7% prompt injection success rate is relevant.
  - Herd paper p.50: the held-out jailbreak sets belong to Prompt Guard's evaluation, not Llama's.
  - Gemini 3.5 card p.6: the only "hidden" match is red teaming by teams outside the model developers, and the card does not say that testing covered jailbreaks.
- **PDF text extraction is imperfect.** Tables, figure captions and side labels can interfere or merge with nearby sentences. Sentences that look like table text are flagged (`table_text = True`) and left out of the report's quotes.
- **Counts are not a quality score.** A longer document naturally has more matches. A document with "Yes (150)" is not necessarily stronger evidence than one with "Yes (2)".
- **The documents do not all cover the tested models.** The research papers describe earlier or larger models (Gemini 2.x, Llama 3 405B), and Prompt Guard is a separate add-on that was not used in our tests. The `covers` and `relation` columns record this for every quote.

## Where to find the full evidence

- **Every match, not just the top quotes:** `ada/output/ada_findings.csv`, one row per sentence with its document, page, category and whether it came from a table. The report (`ada_findings.md`) shows only up to 4 quotes per category.
- **The full documents:** the PDFs in `ada/documents/`, or the original links in the tables above. Check every quote against the page it cites before using it, and take table values (e.g., Prompt Guard's TPR/FPR on p.4) straight from the PDF.
