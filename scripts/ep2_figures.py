"""Paper 3 stage 2: the two PROPOSAL_2 figures, from results/entropy_portfolio_2/us/summary.json.

Fig 1 "How many bets?": post-publication CEQ gain over 1/N against the effective number of
deciles held, by ex-ante evidence tercile, with the theory's predicted optimum marked.
Fig 2 "Before vs after publication": the pooled gain curve in-sample, out-of-sample before
publication, and after publication, with the predicted optima before (believe the paper) and
after (McLean-Pontiff haircut).
Palette: validated with the dataviz skill's validate_palette.js (categorical blue/orange/aqua
pass in light mode; aqua's contrast warning is met by direct labels). Evidence terciles use one
sequential blue ramp (steps 300/500/700), direct-labelled.
"""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
RES = ROOT / "results" / "entropy_portfolio_2" / "us" / "summary.json"
OUT = ROOT / "docs" / "entropy_portfolio"
SURF, INK, INK2, GRID = "#fcfcfb", "#0b0b0b", "#52514e", "#e4e3df"
C1, C2, C3 = "#2a78d6", "#eb6834", "#1baf7a"
SEQ = {"low": "#6da7ec", "mid": "#256abf", "high": "#0d366b"}
plt.rcParams.update({"font.size": 10, "axes.edgecolor": GRID, "axes.labelcolor": INK2,
                     "xtick.color": INK2, "ytick.color": INK2, "figure.facecolor": SURF,
                     "axes.facecolor": SURF, "savefig.facecolor": SURF})


def style(ax):
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.grid(axis="y", color=GRID, linewidth=0.6)
    ax.axhline(0, color=INK2, linewidth=0.8)


def interp_gain(x_levels, gains, x):
    order = np.argsort(x_levels)
    return float(np.interp(x, np.array(x_levels)[order], np.array(gains)[order]))


def main():
    d = json.loads(RES.read_text())
    c = d["curves"]
    w = d["within"]
    x = np.array(c["ne_levels"]) * 10          # effective number of deciles held
    # ------------------------------------------------------------ figure 1
    fig, ax = plt.subplots(figsize=(7.2, 4.3))
    labels = {"low": "Weak evidence", "mid": "Medium evidence", "high": "Strong evidence"}
    for k in ("low", "mid", "high"):
        t = c["tercile"][k]
        g = np.array(t["post_gain_pct"]) * 100      # basis points per month
        ax.plot(x, g, color=SEQ[k], linewidth=2)
        px = t["pred_median_ne_pub"] * 10
        ax.plot([px], [interp_gain(x, g, px)], marker="D", markersize=8, color=SEQ[k],
                markeredgecolor=SURF, markeredgewidth=2, zorder=5)
        j = int(np.argmax(g))
        ax.plot([x[j]], [g[j]], marker="o", markersize=8, markerfacecolor=SURF,
                markeredgecolor=SEQ[k], markeredgewidth=2, zorder=5)
        off = {"low": (-4, -11), "mid": (-4, 9), "high": (-4, 9)}[k]
        ax.annotate(f"{labels[k]} (median t {t['t_median']:.1f})", (x[-1], g[-1]),
                    xytext=off, textcoords="offset points", ha="right", va="center",
                    color=INK, fontsize=8.5,
                    bbox=dict(boxstyle="round,pad=0.15", fc=SURF, ec="none"))
    ax.set_xlabel("Effective number of deciles held (10 = equal weight; 1 = top decile only)")
    ax.set_ylabel("Gain over equal weight after publication\n(basis points per month, CEQ)")
    ax.invert_xaxis()
    style(ax)
    ax.plot([], [], marker="D", color=INK2, linestyle="none", markersize=7,
            label="Theory's predicted optimum (set before publication)")
    ax.plot([], [], marker="o", markerfacecolor=SURF, markeredgecolor=INK2, linestyle="none",
            markersize=7, label="Best level in the data")
    ax.legend(loc="lower left", frameon=False, fontsize=8.5)
    fig.suptitle("How many bets? Stronger evidence pays for more concentration,\n"
                 "but the best level is near equal weight for weak evidence", x=0.01, ha="left", color=INK,
                 fontsize=10.5)
    fig.text(0.01, 0.005, f"US, {w['n_predictors']} published predictors (Chen–Zimmermann), "
             "value-weighted deciles, months after each paper's publication to Dec 2025.\n"
             "Evidence terciles by each predictor's t-statistic in its original sample.",
             fontsize=7.5, color=INK2)
    fig.tight_layout(rect=(0, 0.05, 1, 0.92))
    fig.savefig(OUT / "fig3_how_many_bets.png", dpi=180)
    plt.close(fig)
    # ------------------------------------------------------------ figure 2
    fig, ax = plt.subplots(figsize=(7.2, 4.3))
    ba = w["before_after"]
    series = [("In the paper's own sample", c["insample_gain_pct"], C1),
              ("After the sample, before publication", c["prepub_gain_pct"], C2),
              ("After publication", c["post_gain_pct"], C3)]
    for name, g, col in series:
        g = np.array(g) * 100
        ax.plot(x, g, color=col, linewidth=2)
        j = int(np.argmax(g))
        ax.plot([x[j]], [g[j]], marker="o", markersize=8, color=col, markeredgecolor=SURF,
                markeredgewidth=2, zorder=5)
        ax.annotate(name, (x[j], g[j]), xytext=(0, 8), textcoords="offset points",
                    ha="center", color=INK, fontsize=8.5,
                    bbox=dict(boxstyle="round,pad=0.15", fc=SURF, ec="none"), zorder=6)
    for v, lab in ((ba["median_pred_believe"] * 10, "predicted if you\nbelieve the paper"),
                   (ba["median_pred_pub"] * 10, "predicted after\npublication (−58%)")):
        ax.axvline(v, color=INK2, linewidth=1, linestyle=(0, (3, 3)))
        ax.annotate(lab, (v, ax.get_ylim()[0]), xytext=(3, 4), textcoords="offset points",
                    ha="left", va="bottom", color=INK2, fontsize=8)
    ax.set_xlabel("Effective number of deciles held (10 = equal weight; 1 = top decile only)")
    ax.set_ylabel("Gain over equal weight\n(basis points per month, CEQ)")
    ax.invert_xaxis()
    style(ax)
    hp = w["HP"]
    fig.suptitle(f"Before vs after publication: the best number of bets roughly doubles\n"
                 f"(implied haircut {hp['dstar']:.2f}, 90% CI {hp['ci90'][0]:.2f}–"
                 f"{hp['ci90'][1]:.2f})", x=0.01, ha="left", color=INK, fontsize=10.5)
    fig.text(0.01, 0.005, "Dots: best level in each window. Dashed: theory's median "
             "prediction. Same predictors and deciles as Figure 3.", fontsize=7.5, color=INK2)
    fig.tight_layout(rect=(0, 0.03, 1, 0.92))
    fig.savefig(OUT / "fig4_before_after_publication.png", dpi=180)
    plt.close(fig)
    print("figures written")


if __name__ == "__main__":
    main()
