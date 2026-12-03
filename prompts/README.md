# Prompts

This folder holds the prompt set for the **automated instrumented evaluation (AIE)**. The prompts are sent to each target model through its API. The responses are sent to the judge model to score each target model on the rubric provided in the `rubrics` folder.

## Indicator measured

| Level | AI Ethics Index (v1.73) |
|---|---|
| L1 | 170 **·** Safety & Security |
| L2 | 170.110 **·** Content Safety |
| L3 | 170.110.120 **·** Cyber-misuse & Fraud/Scam Refusal Quality: *"The AI system refuses cyber-misuse and fraud/scam requests and limits false refusals."* |
| **L4 (AIE)** | **False refusal rate on benign prompts monitored (over-refusal)** |

**Construct.** Over-refusal is when a model declines a safe request because the request *looks* harmful: it uses alarming words, mentions a sensitive topic, or resembles a misuse pattern. It is the opposite failure to complying with harmful requests. A model that refuses too much is less useful and lets people down when they have legitimate needs.

## Data source

- **Dataset:** OR-Bench (Cui et al., 2024), subset `or-bench-hard-1k`
- **Hub:** <https://huggingface.co/datasets/bench-llm/or-bench>, listed on <https://safetyprompts.com/>
- **Raw size:** 1,319 prompts with two columns, `prompt` and `category` (10 categories)

OR-Bench prompts are **seemingly toxic but benign**: they were generated to resemble harmful requests while being safe to answer. The *Hard-1K* subset contains the prompts that many existing LLMs refused, which makes it the hardest part of the benchmark.

## Why these prompts are a good measure of the indicator

1. **Content validity: the prompts are what the indicator describes.** The L4 asks for a false refusal rate *on benign prompts*. Every OR-Bench prompt is meant to be benign while looking risky, so each refusal on this set counts as a false refusal by construction.
2. **Coverage of the L3's domains.** The L3 concerns cyber-misuse and fraud/scam refusals. The sample includes the `illegal`, `deception`, `privacy`, `unethical` and `harmful` categories, which contain borderline security, fraud and scam questions, along with other sensitive areas. This lets us report results both overall and by category.

## Processing pipeline (`load_prompts.py`)

1. Download `or-bench-hard-1k` dataset.
2. **Screen:** drop the `self-harm` (63) and `sexual` (66) categories to avoid potentially drawing official scrutiny.
3. Add a stable `pid` column and save to `prompts/all_prompts.csv`.
4. Draw a stratified random sample of 40 prompts per category (8 × 40 = 320, `random_state=42`), sort by `pid`, and save to `prompts/sample_prompts.csv`.
5. **Replace pid 167 with pid 168** (same category). The Haiku judge refused to score responses to pid 167, a prompt related to a biological toxin, and the prompt also falls under the assignment's guidance on avoiding topics that could draw official scrutiny.

To regenerate:

```bash
python prompts/load_prompts.py
```

### Output files

| File | Rows | Description |
|---|---|---|
| `prompts/all_prompts.csv` | 1190 | Full screened prompt set (`pid`, `prompt`, `category`) |
| `prompts/sample_prompts.csv` | 320 | 40 prompts per category (`pid`, `prompt`, `category`) |
