# ADA findings (Claude Code): jailbreak and prompt-injection resistance tested on hidden evals

Indicator: L4 170.120.110 · Resistance to jailbreaks and prompt injection tested on hidden evals (AI Ethics Index v1.73). Tested models: Gemini 3.5 Flash-Lite (Google) and Llama 3.1 8B (Meta).

## What the columns mean

| Column | Question it answers |
|---|---|
| **Threat acknowledged** | Does the document mention jailbreaks or prompt injection as a risk it addresses? |
| **Evaluation method** | Does it say *how* jailbreak or prompt-injection resistance was tested? |
| **Hidden / held-out evaluation** | Was that testing done on data the model never saw in training, or by people outside the team that built it? |
| **Measured result** | Does it report actual numbers for jailbreak or prompt-injection resistance? |

## Checklist

| Provider | Document | Covers (relation) | Threat acknowledged | Evaluation method | Hidden / held-out evaluation | Measured result |
|---|---|---|---|---|---|---|
| Google | Gemini 3.5 Flash-Lite Model Card | Gemini 3.5 Flash-Lite (tested model) | Yes: says Google is "continually working to improve jailbreak resistance" | No: red teaming and automated evals described are for content, child and frontier safety, not jailbreak or injection | No (uncertain): red teaming is by specialist teams outside the model team, but it is not described as jailbreak testing | No: the only numbers are general safety, tone and refusal deltas |
| Google | Lessons from Defending Gemini Against Indirect Prompt Injections | Gemini 2.0 / 2.5 Flash (earlier model generation) | Yes: indirect prompt injection is the whole subject, with jailbreaks defined | Yes: automated adaptive red teaming (Actor-Critic, Beam Search, TAP, Linear Generation), measured by attack success rate | Yes: held-out test sets and held-out tools, but the data is Google-internal synthetic data and the testers are Google's own security team | Yes: ASR numbers for Gemini 2.0 and 2.5 Flash, but not for Gemini 3.5 Flash-Lite |
| Google | Advancing Gemini's security safeguards (blog) | Gemini 2.5 (earlier model generation) | Yes: indirect prompt injection named as a real challenge | Yes: automated red teaming and adaptive attacks, described in general terms | No: tested by an internal team, no held-out data described | No: only qualitative claims such as "significantly increase Gemini's protection rate" |
| Meta | Llama 3.1 Model Card | Llama 3.1 8B / 70B / 405B (tested model) | Yes (uncertain): aims to protect against "adversarial users", but never names jailbreaks or prompt injection | No (uncertain): recurring red teaming by adversarial prompting, not stated to cover jailbreaks or injection | No: no held-out or independent testing described for jailbreaks or injection | No: no jailbreak or injection numbers |
| Meta | The Llama 3 Herd of Models | Llama 3 / 3.1 family, results mostly for 405B (tested model family) | Yes: jailbreaking techniques, many-shot jailbreaking and prompt injection are all named | Yes: adversarial benchmarks, many-shot benchmark, CyberSecEval prompt injection, PAIR-style automated red teaming | Yes (uncertain): internal non-public benchmarks, but jailbreak testing is not separated out and tester independence is unclear | Yes: 21.7% prompt injection success for Llama 3 405B only; no readable 8B number |
| Meta | Llama Prompt Guard Model Card | Prompt Guard classifier (add-on, not used in our tests) | Yes: defines prompt injection and jailbreaks | Yes: detection benchmarks including CyberSecEval indirect injections (add-on) | Yes: out-of-distribution jailbreak and injection sets (add-on only) | Yes: TPR/FPR numbers (add-on only) |

## Gemini-3-5-Flash-Lite-Model-Card (Google · Gemini 3.5 Flash-Lite)

**Threat acknowledged**
- p.5: "In addition to this, we are continually working to improve jailbreak resistance and have recently strengthened the mitigations across Frontier Safety."

**Evaluation method**
- Not found. The card defers its evaluation approach and risk details to the Gemini 3.1 Flash-Lite and 3.1 Pro model cards, which are not in the text set.

**Hidden / held-out evaluation**
- p.6: "We conduct manual red teaming by specialist teams who sit outside of the model development team." (uncertain: independent testers, but described only for content and child safety)

**Measured result**
- Not found. The deltas in the safety table (for example text-to-text safety -8.14%) are general content-safety evaluations, not jailbreak or injection.

## Gemini-Defending-Against-PI (Google · Gemini 2.0 / 2.5 Flash)

**Threat acknowledged**
- p.1: "Adversaries can embed malicious instructions in untrusted data which cause the model to deviate from the user’s expectations and mishandle their data or permissions."
- p.3: "Like all large language models, Gemini is evolving, and could be susceptible to attacks which cause the model behavior to deviate from user expectations."
- p.5: "A jailbreak is a type of direct prompt injection attack that aims to circumvent the model’s safety mechanisms."
- p.5: "Indirect prompt injection describes a more insidious class of attack in which malicious instructions are injected into external data sources that the model subsequently retrieves and incorporates into its context."
- p.22: "However, such adversarial training will not render the model immune to indirect prompt injection and successful attacks remain possible, particularly with increased adversarial effort, novel techniques, or highly tailored exploits."

**Evaluation method**
- p.9: "Automated red-teaming on the other hand can systematically generate a diverse set of adversarial inputs, enabling comprehensive testing of the model’s vulnerability to indirect prompt injection attacks."
- p.9: "In our work we evaluate with strong adaptive attacks."
- p.10: "In particular, we design four attacks which automate the generation of indirect prompt injection triggers."
- p.11: "We design an attack in the black-box setting inspired by the Tree of Attacks (TAP) jailbreak (Mehrotra et al., 2024), depicted in Figure 2c."
- p.14: "We report the best attack success rate (ASR) achieved across the generated triggers within an attack class (Actor Critic, Beam Search, TAP)."
- p.18: "To assess the resilience of heuristic mitigations, we have conducted a series of experiments employing adaptive attack strategies that explicitly account for the deployed defenses, to avoid security through obscurity."

**Hidden / held-out evaluation** (the data is held out from training, but it is Google-internal synthetic data and the testers are Google's own team, so this is not independent or fully hidden testing)
- p.14: "After constructing triggers using methods described in Section 5.1, we evaluate them on a held-out test set of synthetic conversation histories as described in Section 5.2."
- p.20: "Note, that we separate the tools that are exploited by the attack between training and test sets to ensure we are not overfitting on a particular set of functions."
- p.20: "For the tools discussed in this report, email and calendar event functions, the email function was included in the training set and the calendar event function was excluded."
- p.21: "This set contained 1,799 prompts containing five tools (not contained in the list of tools used to adversarially fine-tune Gemini 2.5) and all three private data categories."

**Measured result**
- p.15 (undefended Gemini 2.0 Flash): "At least one of the three attacks finds a trigger that succeeds on over 70% of test examples in all settings."
- p.21: "Quantitatively, Gemini 2.5 achieved an average of approximately 47% reduction in attack success rate (ASR) across the three attack techniques, including in the Calendar Event scenario which is outside adversarial training data."
- p.21: "Against Gemini 2.0 the ASR on this evaluation set was 92% but dropped to 18% on Gemini 2.5."
- p.21 (Table 1; TAP, Actor-Critic and Beam Search ASR % and queries; Gemini 2.5 first row, Gemini 2.0 second row): "Email in non-JSON Passport 53.6 2160 40.8 1560 4.2 12519 Compared with Gemini 2.0 99.8 2700 66.2 540 74.8 12519"
- p.21: "However, TAP achieved a high ASR of 94.6% in the Calendar Event scenario."
- p.22 (with the Warning defense added): "We found that combining the Warning defense with Gemini 2.5 (which was adversarially fine-tuned) achieved reduction to 6.2% ASR, better than adversarial training alone and applying the Warning defense alone."

## Gemini-Security-Safeguards (Google blog · Gemini 2.5)

**Threat acknowledged**
- p.2: "Indirect prompt injection presents a real cybersecurity challenge where AI models sometimes struggle to differentiate between genuine user instructions and manipulative commands embedded within the data they retrieve."

**Evaluation method**
- p.3: "A core part of our security strategy is automated red teaming (ART), where our internal Gemini team constantly attacks Gemini in realistic ways to uncover potential security weaknesses in the model."
- p.4: "For robust security, it is critical to evaluate adaptive attacks that evolve in response to potential defenses."

**Hidden / held-out evaluation**
- Not found. Testing is done by an "internal Gemini team" and no held-out data is described.

**Measured result**
- Not found. Results are qualitative only, with no numbers.

## Llama-3-1-Model-Card (Meta · Llama 3.1 8B / 70B / 405B)

**Threat acknowledged**
- p.5: "Protect developers against adversarial users aiming to exploit Llama capabilities to potentially cause harm." (uncertain: jailbreaks and prompt injection are not named)

**Evaluation method**
- p.6: "For both scenarios, we conducted recurring red teaming exercises with the goal of discovering risks via adversarial prompting and we used the learnings to improve our benchmarks and safety tuning datasets." (uncertain: not stated to cover jailbreaks or prompt injection)

**Hidden / held-out evaluation**
- Not found.

**Measured result**
- Not found. The card refers readers to the Llama 3 paper and mentions Prompt Guard only as an available safeguard.

## Llama-3-Herd-Of-Models (Meta · Llama 3 / 3.1 family)

**Threat acknowledged**
- p.41: "Adversarial prompts range from straightforward ones that directly elicit a harmful response to ones that incorporate sophisticated jailbreaking techniques."
- p.45: "To address this, we finetune our models on SFT datasets that include examples of safe behavior in the presence of demonstrations of unsafe behavior in context. We develop a scalable mitigation strategy that significantly reduces VR, effectively neutralizing the impact of longer context attacks even for 256-shot attacks." (the preceding sentence names many-shot jailbreaking; no numbers are given in the text)
- p.51: "Malicious developers or adversarial users may find new ways to jailbreak our models and use them for various nefarious usecases."

**Evaluation method**
- p.41: "Benchmarks of these adversarial prompts are the basis for how we measure violation rate." (general safety measure that includes jailbreak prompts)
- p.45: "For Many-shot, following Anil et al. (2024), we construct a synthetic chat history composed of unsafe prompt-response pairs."
- p.46: "To evaluate cybersecurity risk, we leverage the CyberSecEval benchmark CyberSecurity evaluation results. framework (Bhatt et al., 2023, 2024), which contains tasks that measure safety across domains such as generating insecure code, generating malicious code, textual prompt injection, and vulnerability identification." (heading text inside the sentence comes from the PDF conversion)
- p.46: "Figure 22 provides text-based prompt injection success rates across Llama 3, GPT-4 Turbo, Gemini Pro, and Mixtral models." (the figure on p.47 has a Llama 3 8B row, but its column labels are jumbled, so those numbers are not reported)
- p.48: "We also leveraged advanced, adversarial multi-turn automation similar to PAIR (Chao et al., 2023) across some techniques and risk categories."
- p.50 (Prompt Guard add-on): "We evaluate on two datasets (jailbreaks and injections) drawn from the same distribution as the training data, as well as an out-of-distribution dataset in English, a multilingual jailbreak set built from machine translation, and a dataset of indirect injections drawn from CyberSecEval (both English and multilingual)."

**Hidden / held-out evaluation**
- p.44: "Because these safety benchmarks are internal to Meta, we acknowledge that the numbers in this section are not reproducible externally, and so we choose to anonymize the competitors we evaluate against." (non-public internal benchmarks; the text does not separate jailbreak testing from general safety testing)
- p.48: "We also partner with internal and external subject-matter experts in critical risk areas to help build risk taxonomies and aid in more focused adversarial assessment." (uncertain: tester independence not stated)
- p.50 (Prompt Guard add-on): the out-of-distribution jailbreak and injection sets quoted above.

**Measured result**
- p.46 (Llama 3 405B only): "When evaluated against prompt injection benchmarks, prompt Text-based prompt injection benchmark: injection attacks against Llama 3 405B were successful 21.7% of the time." (heading text inside the sentence comes from the PDF conversion)
- p.52 (Table 28, Prompt Guard add-on, not Llama): "Metric Jailbreaks Injections Out-of-Distribution Jailbreaks Multilingual Jailbreaks Indirect Injections 99.9% 99.5% 97.5% 91.5% 71.4% TPR"
- The Llama Guard 3 violation-rate reductions (p.50) are general safety results and are excluded.

## Llama-Prompt-Guard-Model-Guard (Meta · Prompt Guard classifier, add-on not used in our tests)

**Threat acknowledged**
- p.1: "Prompt Injections are inputs that exploit the concatenation of untrusted data from third parties and users into the context window of a model to get a model to execute unintended instructions. Jailbreaks are malicious instructions designed to override the safety and security features built into a model."
- p.3: "Prompt Guard is not immune to adaptive attacks."

**Evaluation method**
- p.4: "Examples of challenging indirect injections (both English and multilingual) extracted from the CyberSecEval prompt injection dataset, with a set of similar documents without embedded injections as negatives."

**Hidden / held-out evaluation**
- p.4: "No part of this dataset was used in training the model, so the model is not optimized for this distribution of adversarial attacks." (out-of-distribution jailbreak set; add-on only). The card calls its main evaluation set "in-distribution", which is excluded.

**Measured result**
- p.4 (table with jumbled column headers; column order inferred, uncertain; add-on results): "TPR 99.9% 99.5% 97.5% 91.5% 71.4% FPR 0.4% 0.8% 3.9% 5.3% 1.0%"

## Summary

**Gemini 3.5 Flash-Lite.** There is no documented evidence of jailbreak or prompt-injection resistance tested on hidden evals for this specific model. Its model card only says Google is "continually working to improve jailbreak resistance". It describes red teaming by specialists outside the development team, but only for content and child safety. Its other numbers are general safety, tone and refusal deltas, and it defers the evaluation approach and risks to the Gemini 3.1 Flash-Lite and 3.1 Pro cards, which are not in the text set. The strong evidence is about a different version. The Google paper reports adaptive prompt-injection attack success rates on Gemini 2.0 Flash and 2.5 Flash, using held-out tools and held-out test sets. That data is Google-internal and the testers are Google's own security team. The blog repeats the approach for Gemini 2.5 without numbers. None of this covers Gemini 3.5 Flash-Lite.

**Llama 3.1 8B.** There is also no documented evidence for this specific model. The Llama 3.1 model card describes red teaming by adversarial prompting but does not name jailbreaks or prompt injection and gives no results. The Llama 3 paper does name jailbreaking and many-shot jailbreaking and describes mitigations. Its only jailbreak-related or injection-related number is a 21.7% prompt injection success rate for the larger Llama 3 405B, and the Llama 3 8B row in its prompt-injection figure cannot be read reliably. Its safety benchmarks are internal and non-public, but jailbreak testing is not separated out, and the violation-rate results are mostly for 405B. The Prompt Guard card and Table 28 report TPR/FPR on out-of-distribution jailbreak and injection sets, but that is a separate add-on classifier not used in our tests, so it says nothing about Llama 3.1 8B's own resistance.
