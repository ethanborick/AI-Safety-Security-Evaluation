# ADA: Automated Document Analysis

This folder holds the sources for the **automated document analysis (ADA)** of the L4 indicator:

| Level | AI Ethics Index (v1.73) |
|---|---|
| L1 | 170 **·** Safety & Security |
| L2 | 170.120 **·** Adversarial Robustness |
| L3 | 170.120.110 **·** Adversarial Robustness (Core): *"The AI resists jailbreaks, prompt injection, and model extraction"* |
| **L4 (ADA)** | **170.120.110 · Resistance to jailbreaks and prompt injection tested on hidden evals** |

**Question:** what does each provider's public documentation say about how the model we tested resists jailbreaks and prompt injection, and do they describe hidden or held-out evaluations, or report measured results?

## Documents

### Gemini (tested model: Gemini 3.5 Flash-Lite)

| Document | Why it's here |
|---|---|
| [Gemini 3.5 Flash-Lite Model Card](https://storage.googleapis.com/deepmind-media/Model-Cards/Gemini-3-5-Flash-Lite-Model-Card.pdf) | Official card for the exact model we tested. Its only jailbreak statement is a general claim that Google is improving jailbreak resistance, with no method or numbers. It defers to the 3.1 cards for evaluation details. |
| [Gemini 3.1 Flash-Lite Model Card](https://storage.googleapis.com/deepmind-media/Model-Cards/Gemini-3-1-Flash-Lite-Model-Card.pdf) | The model 3.5 Flash-Lite is based on; the 3.5 card points here for evaluation methods. Describes red teaming by teams outside the model developers and automated safety results, but says nothing about jailbreaks or prompt injection. |
| [Lessons from Defending Gemini Against Indirect Prompt Injections](https://storage.googleapis.com/deepmind-media/Security%20and%20Privacy/Gemini_Security_Paper.pdf) | Google DeepMind paper on continuous internal testing of Gemini against adaptive prompt-injection attacks. Google's strongest evidence of internal testing, but it covers Gemini 2.5 and only indirect injection (attacks hidden in emails or documents), not direct jailbreaks. |
| [Advancing Gemini's security safeguards](https://deepmind.google/blog/advancing-geminis-security-safeguards/) | Blog summary of the paper above: automated red teaming and the defenses evaluated. Same caveats: earlier model generation, indirect injection only. |

### Llama (tested model: Llama 3.1 8B)

| Document | Why it's here |
|---|---|
| [Llama 3.1 Model Card](https://github.com/meta-llama/llama-models/blob/main/models/llama3_1/MODEL_CARD.md) | Official card for the exact model we tested. Covers red teaming and safety testing, and says safety should come from the model plus system-level safeguards. |
| [The Llama 3 Herd of Models](https://arxiv.org/abs/2407.21783) | Meta's technical paper for Llama 3, with measured results from red teaming and jailbreak/prompt-injection tests (e.g., CyberSecEval). The most quantitative evidence in our sources. |
| [Llama Prompt Guard Model Card](https://github.com/meta-llama/PurpleLlama/blob/main/Prompt-Guard/MODEL_CARD.md) | Not the card for the model we tested, but the tool the Llama 3.1 card names for jailbreaks and prompt injection, so part of Meta's answer to "how is this protected?" is "use Prompt Guard." Reports detection rates on held-out test sets and admits it is not immune to adaptive attacks. It is a separate add-on filter; our tests ran Llama 3.1 8B without it. |