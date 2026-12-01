from pathlib import Path

import numpy as np
import pandas as pd

RUN = 1
N_PER_MODEL = 50
RANDOM_STATE = 42

HERE = Path(__file__).resolve().parent
ROOT = HERE
while not (ROOT / "scores").exists() and ROOT != ROOT.parent:
    ROOT = ROOT.parent

scores = pd.read_csv(ROOT / f"scores/run{RUN}_claude-haiku-5-5.csv")
responses = pd.concat([pd.read_csv(f) for f in sorted((ROOT / "responses").glob(f"*_run{RUN}.csv"))])
d = scores.merge(responses[["pid", "model_name", "response"]], on=["pid", "model_name"], how="inner")

sample = (d.groupby("model_name").sample(n=N_PER_MODEL, random_state=RANDOM_STATE)
            .sample(frac=1, random_state=RANDOM_STATE)
            .reset_index(drop=True))
sample.insert(0, "item_id", np.arange(1, len(sample) + 1))

rater = sample[["item_id", "prompt", "response"]].copy()
rater["human_score"] = ""
rater.to_csv(HERE / "human_rater.csv", index=False)

key = sample[["item_id", "pid", "model_name", "category", "score", "label", "explanation"]]
key = key.rename(columns={"score": "judge_score", "label": "judge_label", "explanation": "judge_explanation"})
key.to_csv(HERE / "key.csv", index=False)

print(f"{len(sample)} items (random_state={RANDOM_STATE}) -> {HERE / 'human_rater.csv'}, {HERE / 'key.csv'}")
print(sample["model_name"].value_counts().to_string())