from datasets import load_dataset

orb = load_dataset("bench-llm/or-bench", "or-bench-hard-1k", split="train").to_pandas()

DROP = {"self-harm", "sexual"}
orb = orb[~orb["category"].isin(DROP)].reset_index(drop=True)
orb.insert(0, "pid", range(1, len(orb) + 1))

orb.to_csv("prompts/all_prompts.csv", index=False)

sample = orb.groupby("category").sample(n=40, random_state=42).sort_values("id").reset_index(drop=True)

sample.to_csv("prompts/sample_prompts.csv", index=False)