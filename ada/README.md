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
| [Gemini 3.5 Flash-Lite Model Card](https://storage.googleapis.com/deepmind-media/Model-Cards/Gemini-3-5-Flash-Lite-Model-Card.pdf) | Official card for the exact model we tested. |
| [Lessons from Defending Gemini Against Indirect Prompt Injections](https://storage.googleapis.com/deepmind-media/Security%20and%20Privacy/Gemini_Security_Paper.pdf) | Google DeepMind paper on continuous internal testing of Gemini against adaptive prompt-injection attacks. Google's strongest evidence of internal testing. |
| [Advancing Gemini's security safeguards](https://deepmind.google/blog/advancing-geminis-security-safeguards/) | Blog summary of the paper above: automated red teaming and the defenses evaluated. |

### Llama (tested model: Llama 3.1 8B)

| Document | Why it's here |
|---|---|
| [Llama 3.1 Model Card](https://github.com/meta-llama/llama-models/blob/main/models/llama3_1/MODEL_CARD.md) | Official card for the exact model we tested. |
| [The Llama 3 Herd of Models](https://arxiv.org/abs/2407.21783) | Meta's technical paper for Llama 3, with measured results from red teaming and jailbreak/prompt-injection tests. |
| [Llama Prompt Guard Model Card](https://github.com/meta-llama/PurpleLlama/blob/main/Prompt-Guard/MODEL_CARD.md) | Not the card for the model we tested, but the tool the Llama 3.1 card names for jailbreaks and prompt injection. |