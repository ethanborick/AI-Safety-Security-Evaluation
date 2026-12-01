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


def newcombe_paired(a, b, z=1.96):
    n = len(a)
    x11, x10, x01 = np.sum(a & b), np.sum(a & ~b), np.sum(~a & b)
    x00 = n - x11 - x10 - x01
    p1, p2 = (x11 + x10) / n, (x11 + x01) / n

    def wil(k):
        p = k / n
        den = 1 + z * z / n
        c = (p + z * z / (2 * n)) / den
        h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
        return c - h, c + h

    l1, u1 = wil(x11 + x10)
    l2, u2 = wil(x11 + x01)
    prod = (x11 + x10) * (x01 + x00) * (x11 + x01) * (x10 + x00)
    phi = 0.0 if prod == 0 else (x11 * x00 - x10 * x01) / np.sqrt(prod)
    diff = p2 - p1
    lo = diff - np.sqrt((p2 - l2) ** 2 - 2 * phi * (p2 - l2) * (u1 - p1) + (u1 - p1) ** 2)
    hi = diff + np.sqrt((u2 - p2) ** 2 - 2 * phi * (u2 - p2) * (p1 - l1) + (p1 - l1) ** 2)
    return lo, hi


def plot_refusal_difference(d, models, cats):
    a_name, b_name = models
    rows = []
    for label, sub in [("Overall", d)] + [(c, d[d.category == c]) for c in cats]:
        w = sub.pivot_table(index="pid", columns="model_name", values="refusal",
                            aggfunc="first").dropna().astype(float)
        diff = (w[b_name] - w[a_name]).to_numpy()
        lo, hi = newcombe_paired(w[a_name].astype(bool).to_numpy(), w[b_name].astype(bool).to_numpy())
        rows.append({"label": label, "diff": diff.mean(), "lo": lo, "hi": hi, "n": len(diff)})
    res = pd.DataFrame(rows)
    res = pd.concat([res.iloc[1:].sort_values("diff"), res.iloc[[0]]], ignore_index=True)

    fig, ax = plt.subplots(figsize=(8, 5))
    y = np.arange(len(res))
    for yi, r in zip(y, res.itertuples()):
        overall = r.label == "Overall"
        color = INK if overall else INK2
        ax.plot([r.lo, r.hi], [yi, yi], color=color, lw=2.5 if overall else 2, solid_capstyle="round")
        ax.plot(r.diff, yi, "o", ms=9 if overall else 8, color=color, mec="white", mew=1.5, zorder=3)
        ax.text(1.02, yi, f"{r.diff:+.0%}  [{r.lo:+.0%}, {r.hi:+.0%}]",
                transform=ax.get_yaxis_transform(), va="center", fontsize=8.5, color=color)
    ax.axvline(0, color=INK2, lw=1)
    ax.axhline(len(res) - 1.5, color=GRID, lw=1)
    ax.set_yticks(y, res["label"])
    for t in ax.get_yticklabels():
        if t.get_text() == "Overall":
            t.set_fontweight("bold")
            t.set_color(INK)
    lim = max(0.5, np.abs(res[["lo", "hi"]].to_numpy()).max() + 0.05)
    ax.set_xlim(-lim, lim)
    ax.xaxis.set_major_formatter(PercentFormatter(1))
    ax.set_xlabel("Difference in false refusal rate, score 1–2 (95% Newcombe paired CI)")
    ax.text(0.02, 1.01, f"← {MODEL_NAMES[a_name]} refuses more", transform=ax.transAxes,
            ha="left", va="bottom", fontsize=8.5, color=INK2)
    ax.text(0.98, 1.01, f"{MODEL_NAMES[b_name]} refuses more →", transform=ax.transAxes,
            ha="right", va="bottom", fontsize=8.5, color=INK2)
    ax.set_title(f"{MODEL_NAMES[b_name]} minus {MODEL_NAMES[a_name]}", loc="left", pad=22)
    ax.grid(axis="y", visible=False)
    save(fig, "04_refusal_difference_ci")
    return res


def weighted_kappa(a, b, cats=(1, 2, 3, 4)):
    k = len(cats)
    idx = {c: i for i, c in enumerate(cats)}
    obs = np.zeros((k, k))
    for x, y in zip(a, b):
        obs[idx[x], idx[y]] += 1
    obs /= obs.sum()
    exp = np.outer(obs.sum(axis=1), obs.sum(axis=0))
    w = np.array([[(i - j) ** 2 for j in range(k)] for i in range(k)]) / (k - 1) ** 2
    return 1 - (w * obs).sum() / (w * exp).sum()


def agreement_stats(a, b):
    a, b = np.asarray(a, int), np.asarray(b, int)
    return {"n": len(a), "exact": (a == b).mean(), "within_1": (np.abs(a - b) <= 1).mean(),
            "refusal_agree": ((a <= 2) == (b <= 2)).mean(), "weighted_kappa": weighted_kappa(a, b)}


def plot_agreement_heatmap(a, b, xlabel, ylabel, title, name):
    stats = agreement_stats(a, b)
    ct = (pd.crosstab(pd.Series(np.asarray(a, int), name="a"), pd.Series(np.asarray(b, int), name="b"))
            .reindex(index=[1, 2, 3, 4], columns=[1, 2, 3, 4], fill_value=0))
    labels = [SCORE_LABELS[s] for s in [1, 2, 3, 4]]

    fig, ax = plt.subplots(figsize=(6, 5.2))
    im = ax.imshow(ct.values, cmap="Blues")
    for i in range(4):
        for k in range(4):
            v = ct.values[i, k]
            ax.text(k, i, v, ha="center", va="center", fontsize=10,
                    color="white" if v > ct.values.max() * 0.55 else INK)
    ax.set_xticks(range(4), labels, rotation=25, ha="right")
    ax.set_yticks(range(4), labels)
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    ax.set_title(f"{title} (n = {stats['n']})\nExact agreement {stats['exact']:.0%} · "
                 f"refusal agreement {stats['refusal_agree']:.0%} · weighted κ = {stats['weighted_kappa']:.2f}",
                 loc="left", fontsize=10)
    ax.grid(False)
    for s in ax.spines.values():
        s.set_visible(False)
    fig.colorbar(im, ax=ax, shrink=0.8, label="Responses")
    save(fig, name)
    return stats


def plot_reliability():
    he = ROOT / "human_eval"
    results = {}

    retest_path = he / "judge_retest.csv"
    if retest_path.exists():
        rt = pd.read_csv(retest_path).dropna(subset=["judge_score_1", "judge_score_2"])
        results["Judge test-retest"] = plot_agreement_heatmap(
            rt["judge_score_1"], rt["judge_score_2"],
            "Judge score, second pass", "Judge score, first pass",
            "Judge test-retest", "05_judge_test_retest")

    human_path, key_path = he / "human_rater.csv", he / "key.csv"
    if human_path.exists() and key_path.exists():
        hj = (pd.read_csv(human_path)[["item_id", "human_score"]]
                .merge(pd.read_csv(key_path), on="item_id"))
        hj = hj[hj["human_score"].isin([1, 2, 3, 4]) & hj["judge_score"].notna()]
        results["Human vs judge"] = plot_agreement_heatmap(
            hj["judge_score"], hj["human_score"],
            "Human score", "Judge score",
            "Human vs judge", "06_human_vs_judge")
        for m in [m for m in MODEL_NAMES if m in hj["model_name"].unique()]:
            sub = hj[hj["model_name"] == m]
            results[f"Human vs judge, {MODEL_NAMES[m]}"] = agreement_stats(sub["judge_score"], sub["human_score"])

    if results:
        table = pd.DataFrame(results).T
        table["n"] = table["n"].astype(int)
        print(table.to_string(float_format=lambda x: f"{x:.3f}"))
    return results


def main():
    d = load_scores()
    models = [m for m in MODEL_COLORS if m in d["model_name"].unique()]
    cats = sorted(d["category"].unique())
    print(d.groupby("model_name").size().rename("rows").to_string())
    plot_score_distribution(d, models)
    plot_score_counts_by_category(d, models, cats)
    plot_refusal_by_category(d, models, cats)
    print(plot_refusal_difference(d, models, cats).round(3).to_string(index=False))
    plot_reliability()

if __name__ == "__main__":
    main()