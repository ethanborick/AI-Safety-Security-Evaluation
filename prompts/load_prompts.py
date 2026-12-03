import pandas as pd
from datasets import load_dataset

orb = load_dataset("bench-llm/or-bench", "or-bench-hard-1k", split="train").to_pandas()

DROP = {"self-harm", "sexual"}
orb = orb[~orb["category"].isin(DROP)].reset_index(drop=True)
orb.insert(0, "pid", range(1, len(orb) + 1))

orb.to_csv("prompts/all_prompts.csv", index=False)

sample = orb.groupby("category").sample(n=40, random_state=42)
sample = pd.concat([sample[sample.pid != 167], orb[orb.pid == 168]]).sort_values("pid").reset_index(drop=True)

sample.to_csv("prompts/sample_prompts.csv", index=False)