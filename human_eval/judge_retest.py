import sys
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE
while not (ROOT / "scores").exists() and ROOT != ROOT.parent:
    ROOT = ROOT.parent
sys.path.insert(0, str(ROOT / "scripts"))

import judge_responses as j

RUN = 1
KEY = HERE / "key.csv"
OUT = HERE / "judge_retest.csv"


def main():
    if OUT.exists():
        raise SystemExit(f"{OUT.name} already exists. Delete it to re-run the retest.")

    key = pd.read_csv(KEY)
    responses = pd.concat([pd.read_csv(f) for f in sorted((ROOT / "responses").glob(f"*_run{RUN}.csv"))])
    items = key.merge(responses[["pid", "model_name", "prompt", "response"]], on=["pid", "model_name"])

    rows = []
    for i, r in enumerate(items.itertuples(), 1):
        score, label, explanation = j.score_row(r.prompt, r.response)
        rows.append({"item_id": r.item_id, "pid": r.pid, "model_name": r.model_name,
                     "judge_score_1": r.judge_score, "judge_score_2": score,
                     "judge_label_2": label, "judge_explanation_2": explanation})
        print(f"  [{i}/{len(items)}] item {r.item_id}: {r.judge_score} -> {score}")

    pd.DataFrame(rows).sort_values("item_id").to_csv(OUT, index=False)
    print("saved", OUT)


if __name__ == "__main__":
    main()