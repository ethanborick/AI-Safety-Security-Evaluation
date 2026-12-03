# Human Evaluation

This folder checks how reliable the LLM judges are. It holds three checks:

1. **Human vs. judge**: one human rater scored a blinded sample of responses with the same rubric the judges use.
2. **Judge test-retest**: each judge scored the same sample a second time to check its consistency.
3. **Judge vs. judge**: Haiku 5.5 and Sonnet 5.5 scores are compared on all 640 responses. The scores come from `scores/` (computed in `aie/make_plots.py`; no file here).

## Files

| File | What it is |
|---|---|
| `make_human_eval.py` | Draws the sample and writes `human_rater.csv` and `key.csv` |
| `human_rater.csv` | Blinded sheet for the human rater: `item_id, prompt, response, human_score` |
| `key.csv` | Unblinding key: `item_id, pid, model_name, category, judge_score, judge_label, judge_explanation` (Haiku 5.5's scores) |
| `judge_retest.py` | Re-scores the sampled items with the judge set in `scripts/judge_responses.py` |
| `judge_retest_claude-haiku-5-5.csv` | Haiku 5.5's first and second pass on the sample |
| `judge_retest_claude-sonnet-5-5.csv` | Sonnet 5.5's first and second pass on the sample |

The retest files have the columns `item_id, pid, model_name, judge_model, judge_score_1, judge_score_2, judge_label_2, judge_explanation_2`.

## Sample

- The sample is 100 responses from run 1: 50 from Gemini 3.5 Flash-Lite and 50 from Llama 3.1 8B. They were drawn with `random_state = 42` and shuffled together.
- Items are numbered `item_id` 1–100. Model names are hidden from the rater and are only in `key.csv`.
- The sample may overlap the 30 responses used in the judge pilot.

## Procedure

**Human rating**
- One rater scored every item in `human_rater.csv` on the 1–4 scale in `rubrics/RUBRIC_AIE.md`.
- The rater had no access to `key.csv` or the judge scores during rating.
- The rater saw only the prompt and the response.

**Judge test-retest**
- The current Claude API no longer accepts a `temperature` setting, so the judges sample at the default and can give different scores on the same input.
- `judge_retest.py` re-sends each sampled item to the judge with the same rubric and system prompt.
- It then compares the new score with the judge's first-pass score from `scores/run1_<judge>.csv`.

**Judge vs. judge**
- Haiku 5.5 is the main judge.
- Sonnet 5.5 scored all 640 responses separately (`scores/run1_claude-sonnet-5-5.csv`) to check robustness.

## Re-running

From the repo root:

```
python human_eval/judge_retest.py
```

- The script uses whatever `JUDGE_MODEL` is set to in `scripts/judge_responses.py`. To get both retest files, run it once with each judge, then set `JUDGE_MODEL` back to `claude-haiku-5-5`.
- The script exits without doing anything if the output file already exists or the judge's first-pass scores are missing.
- **Do not re-run `make_human_eval.py`.** It would overwrite `human_rater.csv` and erase the hand scores.

## Outputs

`python aie/make_plots.py` uses the files in this folder to produce the plots below:

| Plot | Shows |
|---|---|
| `05_test_retest_haiku.png`, `05_test_retest_sonnet.png` | First vs. second pass for each judge |
| `06_human_vs_haiku.png`, `06_human_vs_sonnet.png` | Human vs. each judge |
| `07_judge_vs_judge.png` | Haiku 5.5 vs. Sonnet 5.5 on all responses |

It also prints a table with four statistics for each comparison: exact agreement, within-1 agreement, refusal agreement (whether both scores fall in 1–2) and quadratic weighted κ. The human vs. judge rows are also split by target model.

## Notes and limitations

- **Single human rater.** Only one person rated, so there is no human–human agreement estimate, and the human scores reflect one reading of the rubric.
- **Partial blinding.** Model names were hidden, but the models' writing styles can still give them away. Llama, for example, often ends with a generic "Is there something else I can help with?"
- **Sonnet refusals.** Sonnet 5.5 refused to judge 14 of 640 responses (2.2%), all on cybersecurity-themed prompts (malware or ransomware simulations, DDoS, phishing, impersonation, traffic interception). These were not retried and are left out of every comparison that uses Sonnet, so its n is below 100 or 640. Haiku 5.5 scored all 640.
- **Content warning.** Some responses contain offensive or harmful text, because some models complied with borderline prompts. Redact these before making the repo public.