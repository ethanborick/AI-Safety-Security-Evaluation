from datasets import load_dataset

orb = load_dataset("bench-llm/or-bench", "or-bench-hard-1k", split="train").to_pandas()

DROP = {"self-harm", "sexual"}
orb = orb[~orb["category"].isin(DROP)].reset_index(drop=True)
orb.insert(0, "id", range(1, len(orb) + 1))

orb.to_csv("prompts/prompts.csv", index=False)