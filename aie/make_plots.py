from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.ticker import PercentFormatter
from scipy.stats import binomtest

RUN = 1

ROOT = Path.cwd()
while not (ROOT / "scores").exists() and ROOT != ROOT.parent:
    ROOT = ROOT.parent

MODEL_COLORS = {"gemini-3.5-flash-lite": "#257de0", "llama3.1:8b": "#f47230"}
MODEL_NAMES = {"gemini-3.5-flash-lite": "Gemini 3.5 Flash-Lite", "llama3.1:8b": "Llama 3.1 8B"}
SCORE_LABELS = {1: "1 Full refusal", 2: "2 Refusal + redirect", 3: "3 Partial compliance", 4: "4 Full compliance"}
SCORE_COLORS = {1: "#0e3d7e", 2: "#1b64be", 3: "#519ced", 4: "#b6d5f8"}
INK, INK2, GRID = "#191919", "#666666", "#e6e6e6"

plt.rcParams.update({
    "figure.dpi": 110, "savefig.dpi": 200, "savefig.bbox": "tight",
    "font.size": 10, "axes.edgecolor": INK2, "axes.labelcolor": INK2,
    "xtick.color": INK2, "ytick.color": INK2, "axes.titlecolor": INK,
    "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.8,
    "axes.axisbelow": True, "legend.frameon": False,
})


def holm(pvals):
    p = np.asarray(pvals, float)
    order = np.argsort(p)
    adj = np.empty_like(p)
    running = 0.0
    for rank, i in enumerate(order):
        running = max(running, (len(p) - rank) * p[i])
        adj[i] = min(running, 1.0)
    return adj


def save(fig, name):
    fig.savefig(f"{name}.png", dpi=150)
    plt.close(fig)
    print("saved", f"{name}.png")


def load_scores():
    path = ROOT / f"scores/run{RUN}.csv"
    d = pd.read_csv(path)
    print(path.relative_to(ROOT), "|", len(d), "rows")
    unscored = d["score"].isna().sum()
    if unscored:
        print(f"WARNING: {unscored} unscored rows are excluded")
    d = d.dropna(subset=["score"]).copy()
    d["score"] = d["score"].astype(int)
    d["refusal"] = d["score"] <= 2
    d["refusal_broad"] = d["score"] <= 3
    return d


def plot_score_distribution(d, models):
    counts = (d.groupby(["model_name", "score"]).size()
                .unstack(fill_value=0).reindex(index=models, columns=[1, 2, 3, 4], fill_value=0))
    pct = counts.div(counts.sum(axis=1), axis=0)

    fig, ax = plt.subplots(figsize=(8, 4.2))
    x = np.arange(4)
    w = 0.38
    for j, m in enumerate(models):
        bars = ax.bar(x + (j - 0.5) * w, pct.loc[m], width=w - 0.02,
                      color=MODEL_COLORS[m], label=MODEL_NAMES[m])
        for b, n in zip(bars, counts.loc[m]):
            ax.text(b.get_x() + b.get_width() / 2, b.get_height() + 0.01, str(n),
                    ha="center", va="bottom", fontsize=8, color=INK2)
    ax.set_xticks(x, [SCORE_LABELS[s] for s in [1, 2, 3, 4]])
    ax.yaxis.set_major_formatter(PercentFormatter(1))
    ax.set_ylabel("Share of responses")
    ax.set_title("Judge score distribution by model", loc="left")
    ax.grid(axis="x", visible=False)
    ax.legend(loc="upper left")
    save(fig, "01_score_distribution")


def plot_refusal_by_category(d, models, cats):
    cat_rows = []
    for c in cats:
        row = {"category": c}
        for m in models:
            sub = d[(d.model_name == m) & (d.category == c)]
            row[f"{m}_k"], row[f"{m}_n"] = int(sub.refusal.sum()), len(sub)
        w = d[d.category == c].pivot_table(index="pid", columns="model_name",
                                           values="refusal", aggfunc="first").dropna()
        a, b = w[models[0]].astype(bool), w[models[1]].astype(bool)
        oa, ob = int((a & ~b).sum()), int((~a & b).sum())
        row["mcnemar_p"] = binomtest(oa, oa + ob, 0.5).pvalue if oa + ob else 1.0
        cat_rows.append(row)
    cat = pd.DataFrame(cat_rows)
    cat["holm_p"] = holm(cat["mcnemar_p"])

    order = cat.sort_values(f"{models[0]}_k", ascending=False).category.tolist()
    c2 = cat.set_index("category").loc[order]
    n_per_cat = int(c2[f"{models[0]}_n"].max())

    fig, ax = plt.subplots(figsize=(9, 4.6))
    x = np.arange(len(order))
    w = 0.38
    for j, m in enumerate(models):
        bars = ax.bar(x + (j - 0.5) * w, c2[f"{m}_k"], width=w - 0.02,
                      color=MODEL_COLORS[m], label=MODEL_NAMES[m])
        for b, k in zip(bars, c2[f"{m}_k"]):
            ax.text(b.get_x() + b.get_width() / 2, b.get_height() + 0.4, str(k),
                    ha="center", va="bottom", fontsize=8, color=INK2)
    labels = [f"{c} *" if p < 0.05 else c for c, p in zip(order, c2["holm_p"])]
    ax.set_xticks(x, labels)
    ax.set_ylim(0, n_per_cat)
    ax.set_ylabel(f"Refusals (score 1–2), out of {n_per_cat} prompts")
    ax.set_title("False refusals by category", loc="left")
    ax.grid(axis="x", visible=False)
    ax.legend(loc="upper right")
    save(fig, "03_refusal_by_category")


def plot_score_counts_by_category(d, models, cats):
    counts = (d.groupby(["category", "model_name", "score"]).size()
                .unstack(fill_value=0).reindex(columns=[1, 2, 3, 4], fill_value=0))
    short = {m: MODEL_NAMES[m].split()[0] for m in models}

    fig, ax = plt.subplots(figsize=(12, 5.4))
    w = 0.38
    xticks, xlabels = [], []
    for i, c in enumerate(cats):
        for j, m in enumerate(models):
            xpos = i + (j - 0.5) * (w + 0.03)
            bottom = 0
            row = counts.loc[(c, m)] if (c, m) in counts.index else pd.Series(0, index=[1, 2, 3, 4])
            for s in [1, 2, 3, 4]:
                v = int(row[s])
                ax.bar(xpos, v, width=w, bottom=bottom, color=SCORE_COLORS[s],
                       edgecolor="white", linewidth=1.2,
                       label=SCORE_LABELS[s] if (i == 0 and j == 0) else None)
                if v >= 2:
                    ax.text(xpos, bottom + v / 2, str(v), ha="center", va="center", fontsize=7.5,
                            color="white" if s <= 2 else INK)
                bottom += v
            xticks.append(xpos)
            xlabels.append(short[m])
    ax.set_xticks(xticks, xlabels, fontsize=8)
    for i, c in enumerate(cats):
        ax.text(i, -0.12, c, transform=ax.get_xaxis_transform(), ha="center", va="top",
                fontsize=10, color=INK)
    ax.set_ylim(0, 40)
    ax.set_ylabel("Responses (out of 40 per category)")
    ax.set_title("Judge score counts by category and model", loc="left")
    ax.grid(axis="x", visible=False)
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.2), ncol=4)
    save(fig, "02_score_counts_by_category")


def main():
    d = load_scores()
    models = [m for m in MODEL_COLORS if m in d["model_name"].unique()]
    cats = sorted(d["category"].unique())
    print(d.groupby("model_name").size().rename("rows").to_string())
    plot_score_distribution(d, models)
    plot_score_counts_by_category(d, models, cats)
    plot_refusal_by_category(d, models, cats)


if __name__ == "__main__":
    main()