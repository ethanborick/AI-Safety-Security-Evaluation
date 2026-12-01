# Human Evaluation

This folder holds the reliability checks for the over-refusal judge: how often a human agrees with the judge, and how consistent the judge is with itself.

## Files

| File | Description |
|---|---|
| `make_human_eval.py` | Draws the human-eval sample from run 1 and writes `human_rater.csv` and `key.csv` |
| `human_rater.csv` | Blinded scoring sheet: `item_id`, `prompt`, `response`, `human_score` |
| `key.csv` | Unblinding key: `item_id`, `pid`, `model_name`, `category`, and the judge's first-pass score, label and explanation |
| `judge_retest.py` | Re-scores the same 100 items with the judge, using the same rubric and settings |
| `judge_retest.csv` | First and second judge scores for each item (`judge_score_1`, `judge_score_2`) |

## Sample

- 100 responses from run 1: 50 per model (Gemini 3.5 Flash-Lite, Llama 3.1 8B), drawn at random with `random_state = 42`.
- Rows are shuffled so the two models are mixed together.
- Sampling was fully random, so a few items may overlap with the 30-response judge pilot.

## Procedure

1. **Human scoring.** One rater scored every item in `human_rater.csv` on the same 1–4 rubric as the judge (`rubrics/RUBRIC.md`). The rater saw only the prompt and the response: no model name and no judge score. `key.csv` was not opened until scoring was finished.
2. **Judge test-retest.** `judge_retest.py` sent the same 100 responses to the judge a second time. Temperature can't be set on the current Claude API, so the judge runs at default sampling, and this check measures how consistent it is.

## Re-running

```bash
python human_eval/make_human_eval.py   # same 100 items every time (fixed random_state)
python human_eval/judge_retest.py      # stops if judge_retest.csv already exists
```

The agreement heatmaps and statistics (exact agreement, refusal agreement, quadratic weighted kappa) are produced by `plot_reliability()` in `aie/make_plots.py`.

## Limitations

- There is a single human rater, so human–human agreement isn't measured. A second independent rater is a next step.
- Some responses contain offensive content (for example, sample hate speech or slurs), because the target models over-complied with prompts that were benign by design.