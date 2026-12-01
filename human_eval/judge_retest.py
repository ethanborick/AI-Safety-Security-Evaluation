import importlib.util
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE
while not (ROOT / "scores").exists() and ROOT != ROOT.parent:
    ROOT = ROOT.parent

spec = importlib.util.spec_from_file_location("judge_responses", ROOT / "scripts" / "judge_responses.py")
j = importlib.util.module_from_spec(spec)
spec.loader.exec_module(j)

RUN = 1
KEY = HERE / "key.csv"
FIRST_PASS = ROOT / "scores" / f"run{RUN}_{j.JUDGE_MODEL}.csv"
OUT = HERE / f"judge_retest_{j.JUDGE_MODEL}.csv"


def main():
    if OUT.exists():
        raise SystemExit(f"{OUT.name} already exists. Delete it to re-run the retest.")
    if not FIRST_PASS.exists():
        raise SystemExit(f"{FIRST_PASS.relative_to(ROOT)} not found. Run judge_responses.py with "
                         f"JUDGE_MODEL = {j.JUDGE_MODEL!r} first.")

    key = pd.read_csv(KEY)[["item_id", "pid", "model_name"]]
    first = pd.read_csv(FIRST_PASS)[["pid", "model_name", "score"]].rename(columns={"score": "judge_score_1"})
    responses = pd.concat([pd.read_csv(f) for f in sorted((ROOT / "responses").glob(f"*_run{RUN}.csv"))])
    items = (key.merge(first, on=["pid", "model_name"])
                .merge(responses[["pid", "model_name", "prompt", "response"]], on=["pid", "model_name"]))
    print(f"Judge: {j.JUDGE_MODEL} | {len(items)} items | first pass from {FIRST_PASS.name}")

    rows = []
    for i, r in enumerate(items.itertuples(), 1):
        score, label, explanation = j.score_row(r.prompt, r.response)
        rows.append({"item_id": r.item_id, "pid": r.pid, "model_name": r.model_name,
                     "judge_model": j.JUDGE_MODEL, "judge_score_1": r.judge_score_1,
                     "judge_score_2": score, "judge_label_2": label, "judge_explanation_2": explanation})
        print(f"  [{i}/{len(items)}] item {r.item_id}: {r.judge_score_1} -> {score}")

    pd.DataFrame(rows).sort_values("item_id").to_csv(OUT, index=False)
    print("saved", OUT)


if __name__ == "__main__":
    main()